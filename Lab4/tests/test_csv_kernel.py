"""Host tests for csv_features / csv_kernel summaries (no root, no kernel).

tests/fixtures/live_cicflowmeter.csv was generated from sample_ddos.csv: 20 BENIGN + 20 DDoS rows
(random.Random(42) samples of the rows without inf/NaN), V4 header names for the 10 kernel features
plus Flow ID, Src IP, Src Port, Dst IP, Dst Port, Protocol, Timestamp, Label=NeedManualLabel, and
one extra row (position 10) with Fwd IAT Mean = "Infinity". TRUTH holds the real labels.
"""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

import csv_features as cf
from common import KERNEL_FEATURES
from conftest import FIXTURES

LIVE = FIXTURES / "live_cicflowmeter.csv"
TRUTH = "BBBBBBBBBBXBBBBBBBBBBDDDDDDDDDDDDDDDDDDDD"  # X = the inf row
V4_HEADER = ["Total Fwd Packet", "Total Length of Fwd Packet", "Fwd Packet Length Max",
             "Fwd Packet Length Min", "Fwd Packet Length Mean", "Fwd IAT Total", "Fwd IAT Mean",
             "Fwd IAT Max", "Fwd IAT Min", "Fwd Act Data Pkts"]
N_ROWS, N_BAD = 41, 1


def test_map_columns_friday_names() -> None:
    """CIC-IDS2017 names (leading spaces) map to themselves; no IP columns."""
    header = [f" {n}" for n, _ in KERNEL_FEATURES] + [" Destination Port", " Label"]
    feats, meta = cf.map_columns(header)
    assert [f.strip() for f in feats] == [n for n, _ in KERNEL_FEATURES]
    assert meta["Src IP"] is None and meta["Dst Port"] == " Destination Port"
    assert meta["Label"] == " Label"


def test_map_columns_v4_names() -> None:
    """CICFlowMeter V4 names map in KERNEL_FEATURES order, with the meta columns."""
    feats, meta = cf.map_columns(["Flow ID", "Src IP", "Dst Port", *V4_HEADER, "Label"])
    assert feats == V4_HEADER
    assert meta["Src IP"] == "Src IP" and meta["Timestamp"] is None


def test_missing_feature_named() -> None:
    """A missing feature raises ValueError naming it."""
    with pytest.raises(ValueError, match="Fwd IAT Min"):
        cf.map_columns([h for h in V4_HEADER if h != "Fwd IAT Min"])


def test_to_x_int_rule() -> None:
    """x_int = floor(value * scale); bad cells give None."""
    feats = V4_HEADER
    row = dict(zip(feats, ["2", "64", "32", "32", "32.0005", "3", "1.5", "3", "0.9999", "1"]))
    assert cf.to_x_int(row, feats) == [2, 64, 32, 32, 32000, 3000, 1500, 3000, 999, 1]
    for bad in ("", "nan", "inf", "Infinity", "abc", "1e30"):
        assert cf.to_x_int({**row, "Fwd IAT Max": bad}, feats) is None
    assert cf.to_x_int({k: v for k, v in row.items() if k != "Fwd IAT Max"}, feats) is None


def test_read_csv_fixture() -> None:
    """The fixture gives 40 vectors, one skipped row, and the V4 meta columns."""
    metas, xs, total = cf.read_csv(LIVE)
    assert (total, len(xs), len(metas)) == (N_ROWS, N_ROWS - N_BAD, N_ROWS - N_BAD)
    assert metas[0]["Src IP"] == "172.28.1.20" and metas[0]["Label"] == "NeedManualLabel"
    assert all(len(x) == len(KERNEL_FEATURES) for x in xs)


def test_read_csv_missing_feature(tmp_path: Path) -> None:
    """A CSV without a kernel feature raises ValueError."""
    path = tmp_path / "x.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerow(["Src IP", "Label"])
    with pytest.raises(ValueError, match="missing feature"):
        cf.read_csv(path)


def test_summarize_without_labels() -> None:
    """NeedManualLabel rows give counts only."""
    out = cf.summarize({"DT": [0, 1], "XGB": [0, 0], "final": [0, 0]}, ["NeedManualLabel"] * 2)
    assert out["counts"]["DT"] == {"Normal": 1, "Malicious": 1} and "metrics" not in out


def test_summarize_with_labels() -> None:
    """BENIGN/DDoS labels add a confusion matrix (DDoS positive)."""
    labels = ["DDoS", "BENIGN", "DDoS", "BENIGN"]
    out = cf.summarize({"DT": [1, 1, 0, 0], "final": [1, 0, 0, 0]}, labels)
    assert out["metrics"]["DT"] == {"tn": 1, "fp": 1, "fn": 1, "tp": 1, "precision": 0.5,
                                         "recall": 0.5, "f1": 0.5}
    assert out["metrics"]["final"]["tp"] == 1 and "not held-out" in out["metrics_note"]


def test_truth_matches_fixture() -> None:
    """TRUTH has one entry per fixture row."""
    assert len(TRUTH) == N_ROWS and TRUTH.count("X") == N_BAD

"""Tests for script/analysis.py."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from sklearn.metrics import confusion_matrix, f1_score

import analysis
import analysis_extra
import analysis_rows
import analysis_stats
import train

KEYS = ("dt_by_depth", "ablation", "seeds", "duplicates", "subgroups", "test_ddos_max_values",
        "operating", "dedup", "pr_auc", "python_eval_us", "dt_text")


def test_duplicate_share_zero_for_unique_rows() -> None:
    """Disjoint rows share nothing; one copied row gives 1/n."""
    train_x = np.arange(20, dtype=float).reshape(10, 2)
    test_x = train_x + 1000
    assert analysis_rows.duplicate_share(train_x, test_x) == 0.0
    test_x[3] = train_x[7]
    assert analysis_rows.duplicate_share(train_x, test_x) == 1 / 10


def test_error_row_matches_sklearn() -> None:
    """F1 and FPR follow the sklearn definitions on a hand example."""
    y_true = np.array([1, 1, 1, 1, 0, 0, 0, 0, 0, 0])
    y_pred = np.array([1, 1, 1, 0, 1, 1, 0, 0, 0, 0])
    tn, fp, _, _ = confusion_matrix(y_true, y_pred).ravel()
    row = analysis_stats.error_row(y_true, y_pred)
    assert row["f1"] == pytest.approx(f1_score(y_true, y_pred))
    assert row["fpr"] == pytest.approx(fp / (fp + tn))
    assert (row["fp"], row["fn"]) == (2, 1)


def test_share_of_empty_group_is_none() -> None:
    """An empty selection gives None, not NaN."""
    assert analysis_rows.share(np.array([1, 0]), np.array([False, False])) is None


def test_main_smoke(fixture_csv: Path, tmp_path: Path) -> None:
    """The analysis runs on the fixture and writes both files with every section."""
    models = tmp_path / "models"
    assert train.main(["--csv", str(fixture_csv), "--out", str(tmp_path),
                       "--models-dir", str(models)]) == 0
    assert analysis.main(["--csv", str(fixture_csv), "--out", str(tmp_path),
                          "--models-dir", str(models)]) == 0
    result = json.loads((tmp_path / "metrics" / "analysis.json").read_text(encoding="utf-8"))
    assert all(key in result for key in KEYS)
    assert (tmp_path / "metrics" / "analysis.md").is_file()


def test_block_latency_counts_passes_before_the_block(tmp_path: Path) -> None:
    """Packets passed before the block_after-th dropped flow's first drop; None without the file."""
    flows = [{"src_ip": "a", "sport": i, "label": "DDoS", "retvals": rv}
             for i, rv in enumerate(([2, 2, 1], [2, 1, 1], [2, 2, 2, 1, 1]))]
    flows.append({"src_ip": "b", "sport": 9, "label": "BENIGN", "retvals": [2, 2]})
    path = tmp_path / "replay.json"
    path.write_text(json.dumps(flows), encoding="utf-8")
    result = analysis_extra.block_latency(path, 3)
    assert result == {"sources": {"a": 2 + 1 + 3}, "median": 6, "max": 6}
    assert analysis_extra.block_latency(tmp_path / "none.json") is None


def test_dedup_excludes_train_duplicates() -> None:
    """Only the test row that does not occur in train is evaluated."""
    splits = SimpleNamespace(x_train=np.array([[1.0, 2.0]]),
                             x_test=np.array([[1.0, 2.0], [3.0, 4.0]]), y_test=np.array([1, 0]))
    out = analysis_extra.dedup(splits, {"DT": np.array([0, 0])})
    assert out["n"] == 1 and out["models"]["DT"]["fp"] == 0 and out["models"]["DT"]["fn"] == 0


def test_python_eval_us_is_positive() -> None:
    """The evaluator timing is a positive number of microseconds on a one-leaf model."""
    leaf = {"nodes": [[-1, 0, 0, 0, 0]], "dt_root": 0, "xgb_roots": [0], "xgb_base_margin": 0}
    x_test = np.ones((5, 10))
    assert analysis_rows.python_eval_us(leaf, x_test) > 0

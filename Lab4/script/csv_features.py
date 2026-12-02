"""CICFlowMeter CSV to kernel feature vectors, and verdict summaries (stdlib only).

The header mapping idea (ISCX name -> CICFlowMeter V4 name, matched on lowercase [a-z0-9]) is
ported from ../Lab2/src/ddosids/colmap.py (code only). Units follow CLAUDE.md 5.1 and 5.2.
"""
from __future__ import annotations

import csv
import math
import re
from pathlib import Path
from typing import Any, Iterable, Sequence

from common import KERNEL_FEATURES, NEGATIVE_LABEL, POSITIVE_LABEL, V_MALICIOUS

V4_ALIASES = {"Total Fwd Packets": ("Total Fwd Packet",),
              "Total Length of Fwd Packets": ("Total Length of Fwd Packet",),
              "act_data_pkt_fwd": ("Fwd Act Data Pkts",)}
META_ALIASES = {"Src IP": ("Source IP",), "Src Port": ("Source Port",),
                "Dst IP": ("Destination IP",), "Dst Port": ("Destination Port",),
                "Timestamp": (), "Label": ()}
INT64 = 2**63
VERDICT_TXT = {0: "Normal", V_MALICIOUS: "Malicious"}
NOTE = ("The Friday CSV includes the training rows, so these are not held-out scores."
        " Metrics use the CSV Label column (DDoS positive).")


def _norm(name: str) -> str:
    """Lowercase a column name and keep only [a-z0-9].

    Args:
        name: Raw header name.

    Returns:
        The normalised name.
    """
    return re.sub(r"[^a-z0-9]", "", name.lower())


def map_columns(header: Iterable[str]) -> tuple[list[str], dict[str, str | None]]:
    """Find the 10 feature columns and the meta columns in a CSV header.

    Args:
        header: Raw header names (leading spaces are fine).

    Returns:
        (feature columns in KERNEL_FEATURES order, meta name -> column or None).

    Raises:
        ValueError: A kernel feature has no matching column (the message names it).
    """
    found: dict[str, str] = {}
    for raw in header:
        found.setdefault(_norm(raw), raw)

    def find(names: Sequence[str]) -> str | None:
        return next((found[_norm(n)] for n in names if _norm(n) in found), None)

    feats = []
    for name, _ in KERNEL_FEATURES:
        col = find((name, *V4_ALIASES.get(name, ())))
        if col is None:
            raise ValueError(f"missing feature column: {name!r}")
        feats.append(col)
    return feats, {m: find((m, *alt)) for m, alt in META_ALIASES.items()}


def to_x_int(row: dict[str, Any], feats: Sequence[str]) -> list[int] | None:
    """Convert one row to kernel units: floor(value * scale), as export_model.to_int_features.

    Args:
        row: DictReader row.
        feats: Feature columns in KERNEL_FEATURES order.

    Returns:
        The 10 integers, or None for an empty, NaN, infinite, unparseable or int64-overflowing cell.
    """
    out = []
    for col, (_, scale) in zip(feats, KERNEL_FEATURES):
        try:
            value = float(row[col]) * scale
        except (KeyError, TypeError, ValueError):
            return None
        if not math.isfinite(value) or abs(value) >= INT64:
            return None
        out.append(math.floor(value))
    return out


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[list[int]], int]:
    """Read the CSV and keep the rows that convert.

    Args:
        path: Flow CSV.

    Returns:
        (meta of each kept row, kernel vectors, rows read).

    Raises:
        ValueError: A kernel feature column is missing.
    """
    metas, xs, total = [], [], 0
    with path.open(newline="", encoding="utf-8-sig", errors="replace") as handle:
        reader = csv.DictReader(handle)
        feats, meta = map_columns(reader.fieldnames or [])
        for row in reader:
            total += 1
            vec = to_x_int(row, feats)
            if vec is not None:
                xs.append(vec)
                metas.append({m: (row.get(c) or "").strip() if c else "" for m, c in meta.items()})
    return metas, xs, total


def _confusion(truth: list[int], pred: list[int]) -> dict[str, float]:
    """Confusion matrix and precision, recall, F1 (positive = DDoS).

    Args:
        truth: 0/1 labels.
        pred: 0/1 verdicts.

    Returns:
        tn, fp, fn, tp, precision, recall, f1 (0.0 when undefined).
    """
    tp = sum(t and p for t, p in zip(truth, pred))
    fp = sum(p for p in pred) - tp
    fn = sum(truth) - tp
    tn = len(truth) - tp - fp - fn
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return {"tn": tn, "fp": fp, "fn": fn, "tp": tp, "precision": prec, "recall": rec, "f1": f1}


def summarize(verdicts: dict[str, list[int]], labels: list[str]) -> dict[str, Any]:
    """Count verdicts per model and, when every label is BENIGN or DDoS, score them.

    Args:
        verdicts: "DT", "XGB", "final" -> 0/1 lists.
        labels: CSV Label of each classified row.

    Returns:
        {"counts": ..., and "metrics" + "metrics_note" only for fully labelled data}.
    """
    out: dict[str, Any] = {"counts": {k: {VERDICT_TXT[0]: v.count(0), VERDICT_TXT[1]: v.count(1)}
                                      for k, v in verdicts.items()}}
    if labels and all(lab in (NEGATIVE_LABEL, POSITIVE_LABEL) for lab in labels):
        truth = [int(lab == POSITIVE_LABEL) for lab in labels]
        out["metrics"] = {k: _confusion(truth, v) for k, v in verdicts.items()}
        out["metrics_note"] = NOTE
    return out

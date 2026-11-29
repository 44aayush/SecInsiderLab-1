"""Duplicate, subgroup and operating-point tables of the deployed integer model (host only)."""
from __future__ import annotations

import statistics
import time
from pathlib import Path
from typing import Any

import numpy as np

import analysis_stats as st
import common
import export_model as em
import kmodel
import preprocess as pp

FWD_MAX_COL = 2
EVAL_ROWS = 2000  # rows timed by python_eval_us
EVAL_PASSES = 5
US_PER_S = 1_000_000
SUBGROUP_VALUES = (20, 6)
BENIGN_SUBGROUP_VALUE = 6
MINUTES_PER_HOUR = 60
CLASS_NAMES = {0: common.NEGATIVE_LABEL, 1: common.POSITIVE_LABEL}


def duplicate_share(train_x: np.ndarray, test_x: np.ndarray) -> float:
    """Share of test rows that also occur (exactly) in the training rows.

    Args:
        train_x: Training rows.
        test_x: Test rows.

    Returns:
        Fraction in [0, 1]; 0.0 for an empty test set.
    """
    if len(test_x) == 0:
        return 0.0
    seen = {row.tobytes() for row in np.ascontiguousarray(train_x, dtype=np.float64)}
    hits = sum(row.tobytes() in seen for row in np.ascontiguousarray(test_x, dtype=np.float64))
    return hits / len(test_x)


def duplicates(splits: pp.KernelSplits) -> dict[str, Any]:
    """Duplicate share of the test rows in train, overall and per class.

    Args:
        splits: Kernel splits.

    Returns:
        {feature set: {overall, BENIGN, DDoS}}.
    """
    out: dict[str, Any] = {}
    for name, cols in (("all10", st.ABLATION_GROUPS["all10"]), ("size_count", st.SIZE_COUNT)):
        row = {"overall": duplicate_share(splits.x_train[:, cols], splits.x_test[:, cols])}
        for label, cls in CLASS_NAMES.items():
            row[cls] = duplicate_share(splits.x_train[:, cols],
                                       splits.x_test[splits.y_test == label][:, cols])
        out[name] = row
    return out


def kernel_verdicts(kdict: dict[str, Any], x_test: np.ndarray) -> dict[str, np.ndarray]:
    """Verdicts of the deployed integer model (DT, XGB, ALL = both agree).

    Args:
        kdict: Kernel model.
        x_test: Raw float test features.

    Returns:
        {"DT": 0/1 array, "XGB": 0/1 array, "ALL": 0/1 array}.
    """
    dt, margin = em.kernel_predictions(kdict, em.to_int_features(x_test))
    xgb = np.array([kmodel.xgb_verdict(int(m)) for m in margin], dtype=np.int64)
    both = np.array([kmodel.final_verdict(common.MODE_ALL, int(d), int(x))
                     for d, x in zip(dt, xgb)], dtype=np.int64)
    return {"DT": dt, "XGB": xgb, "ALL": both}


def share(flags: np.ndarray, mask: np.ndarray) -> float | None:
    """Share of the masked rows that are flagged.

    Args:
        flags: 0/1 verdicts.
        mask: Boolean row selection.

    Returns:
        Fraction in [0, 1], or None when the selection is empty (no NaN in the JSON).
    """
    return float(flags[mask].mean()) if mask.any() else None


def subgroups(splits: pp.KernelSplits, verdicts: dict[str, np.ndarray]) -> dict[str, Any]:
    """Share predicted Malicious per Fwd Packet Length Max group of DDoS rows, and for BENIGN.

    Args:
        splits: Kernel splits.
        verdicts: Output of kernel_verdicts.

    Returns:
        {"subgroups": {...}, "test_ddos_max_values": {value: count}}.
    """
    ddos = splits.y_test == 1
    fwd_max = splits.x_test[:, FWD_MAX_COL]
    groups = {f"DDoS max={v}": ddos & (fwd_max == v) for v in SUBGROUP_VALUES}
    other = ddos & ~np.isin(fwd_max, SUBGROUP_VALUES)
    if other.any():
        groups["DDoS other"] = other
    benign = splits.y_test == 0
    groups[f"BENIGN max={BENIGN_SUBGROUP_VALUE}"] = benign & (fwd_max == BENIGN_SUBGROUP_VALUE)
    groups["BENIGN"] = benign
    table = {name: {"n": int(mask.sum()), **{m: share(v, mask) for m, v in verdicts.items()}}
             for name, mask in groups.items()}
    values, counts = np.unique(fwd_max[ddos], return_counts=True)
    return {"subgroups": table, "test_ddos_max_values": {str(int(v)): int(c)
                                                          for v, c in zip(values, counts)}}


def operating(splits: pp.KernelSplits, verdicts: dict[str, np.ndarray],
              flows_per_min: int) -> dict[str, Any]:
    """Test FPR of each kernel model and the implied false flow drops per hour.

    A Malicious verdict drops only its own 5-tuple, so FPR x flow rate counts false flow drops;
    a false source block needs block_after false positives from one source within the escalation
    window and is much rarer.

    Args:
        splits: Kernel splits.
        verdicts: Output of kernel_verdicts.
        flows_per_min: Live benign flow rate.

    Returns:
        {model: {fpr, false_flow_drops_per_hour}}.
    """
    benign = splits.y_test == 0
    fprs = {m: share(v, benign) for m, v in verdicts.items()}
    return {m: {"fpr": f, "false_flow_drops_per_hour":
                None if f is None else f * flows_per_min * MINUTES_PER_HOUR}
            for m, f in fprs.items()}


def deployed_depths(kdict: dict[str, Any]) -> tuple[int, int]:
    """Deployed (DT depth, XGB depth) from the kernel model meta.

    Args:
        kdict: Kernel model.

    Returns:
        (dt_depth, xgb_depth).
    """
    meta = kdict["meta"]
    return int(meta["dt_depth"]), int(meta["xgb_depth"])


def load_kernel(models_dir: Path) -> dict[str, Any]:
    """Load the deployed kernel model.

    Args:
        models_dir: Directory holding kernel_model.json.

    Returns:
        Kernel model dict.
    """
    return kmodel.load(models_dir / common.KERNEL_MODEL_PATH.name)


def python_eval_us(kdict: dict[str, Any], x_test: np.ndarray) -> float:
    """Median time of the pure-Python integer evaluator per classification, in microseconds.

    One classification is kmodel.dt_verdict plus kmodel.xgb_margin on one row. The first
    EVAL_ROWS test rows are timed in EVAL_PASSES passes; the median pass is reported (RV-15).

    Args:
        kdict: Kernel model.
        x_test: Raw float test features.

    Returns:
        Microseconds per classification.
    """
    rows = em.to_int_features(x_test[:EVAL_ROWS]).tolist()
    passes = []
    for _ in range(EVAL_PASSES):
        start = time.perf_counter()
        for row in rows:
            kmodel.dt_verdict(kdict, row)
            kmodel.xgb_margin(kdict, row)
        passes.append((time.perf_counter() - start) / len(rows) * US_PER_S)
    return statistics.median(passes)

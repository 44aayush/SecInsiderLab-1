"""Model tables for the report (host only): shallow-tree baselines, ablation, seed variance.

Every function returns plain Python values (rounded later by analysis.py). Models are fitted with
the same hyper-parameters as ``train.py``; the deployed depths come from the kernel model meta.
"""
from __future__ import annotations

import dataclasses
from typing import Any, Callable

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

import common
import preprocess as pp
import train

BASELINE_DEPTHS = (1, 2, 3, 4, 6, 8, 10)
SEEDS = (1, 7, 42, 123, 2026)
SIZE_COUNT = [0, 1, 2, 3, 4, 9]
ABLATION_GROUPS = {"all10": list(range(common.N_FEATURES)), "size_count [0-4,9]": SIZE_COUNT,
                   "no_size [0,5-8]": [0, 5, 6, 7, 8], "iat_only [5-8]": [5, 6, 7, 8]}


def error_row(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float | int]:
    """F1 and confusion counts of hard predictions (DDoS = positive).

    Args:
        y_true: Labels.
        y_pred: 0/1 predictions.

    Returns:
        {f1, fp, fn, fpr}.
    """
    tp = int(((y_true == 1) & (y_pred == 1)).sum())
    fp = int(((y_true == 0) & (y_pred == 1)).sum())
    fn = int(((y_true == 1) & (y_pred == 0)).sum())
    tn = int(((y_true == 0) & (y_pred == 0)).sum())
    f1 = 2 * tp / (2 * tp + fp + fn) if tp else 0.0
    return {"f1": f1, "fp": fp, "fn": fn, "fpr": fp / (fp + tn) if fp + tn else 0.0}


def fit_seeded(x: np.ndarray, y: np.ndarray, depths: tuple[int, int],
               seed: int) -> tuple[DecisionTreeClassifier, XGBClassifier]:
    """Fit DT and XGB like train.py but with an explicit random_state.

    Args:
        x: Training features.
        y: Training labels.
        depths: (DT depth, XGB depth).
        seed: random_state.

    Returns:
        (DT, XGB).
    """
    dt = DecisionTreeClassifier(max_depth=depths[0], random_state=seed).fit(x, y)
    xgb = XGBClassifier(n_estimators=common.XGB_TREES, max_depth=depths[1],
                        learning_rate=common.XGB_LR, tree_method="hist", eval_metric="logloss",
                        n_jobs=-1, random_state=seed).fit(x, y, verbose=False)
    return dt, xgb


def dt_by_depth(splits: pp.KernelSplits) -> dict[str, Any]:
    """Shallow-tree baselines: validation and test scores per depth.

    Args:
        splits: Kernel splits.

    Returns:
        {depth: {val_f1, test_f1, fp, fn, fpr, nodes}}.
    """
    rows = {}
    for depth in BASELINE_DEPTHS:
        tree = train.fit_dt(splits, depth)
        test = error_row(splits.y_test, tree.predict(splits.x_test))
        rows[str(depth)] = {"val_f1": error_row(splits.y_val, tree.predict(splits.x_val))["f1"],
                            "test_f1": test["f1"], "fp": test["fp"], "fn": test["fn"],
                            "fpr": test["fpr"], "nodes": int(tree.tree_.node_count)}
    return rows


def ablation(splits: pp.KernelSplits, depths: tuple[int, int]) -> dict[str, Any]:
    """Feature-group ablation at the deployed depths.

    Args:
        splits: Kernel splits.
        depths: (DT depth, XGB depth).

    Returns:
        {group: {"DT": row, "XGB": row}} with error_row rows.
    """
    out: dict[str, Any] = {}
    for name, cols in ABLATION_GROUPS.items():
        sub = dataclasses.replace(splits, x_train=splits.x_train[:, cols],
                                  x_val=splits.x_val[:, cols], x_test=splits.x_test[:, cols])
        dt, xgb = train.fit_dt(sub, depths[0]), train.fit_xgb(sub, depths[1])
        out[name] = {"DT": error_row(sub.y_test, dt.predict(sub.x_test)),
                     "XGB": error_row(sub.y_test, xgb.predict(sub.x_test))}
    return out


def _summary(per_seed: dict[str, Any], fn: Callable[[np.ndarray], Any]) -> dict[str, Any]:
    """Aggregate per-seed F1 and FPR with fn.

    Args:
        per_seed: {seed: {model: error_row}}.
        fn: Reduction over the seeds (mean or sample std).

    Returns:
        {model: {f1, fpr}}.
    """
    return {m: {k: float(fn(np.array([r[m][k] for r in per_seed.values()])))
                for k in ("f1", "fpr")} for m in ("DT", "XGB")}


def seed_variance(splits: pp.KernelSplits, depths: tuple[int, int]) -> dict[str, Any]:
    """Re-split the cleaned rows with several seeds and refit.

    Args:
        splits: Kernel splits (the three parts are concatenated again).
        depths: (DT depth, XGB depth).

    Returns:
        {"per_seed": {seed: {DT, XGB}}, "mean": {...}, "std": {...}} of test F1 and FPR.
    """
    x = np.concatenate([splits.x_train, splits.x_val, splits.x_test])
    y = np.concatenate([splits.y_train, splits.y_val, splits.y_test])
    per_seed: dict[str, Any] = {}
    for seed in SEEDS:
        x_tr, x_te, y_tr, y_te = train_test_split(x, y, test_size=common.TEST_FRAC, stratify=y,
                                                  random_state=seed)
        dt, xgb = fit_seeded(x_tr, y_tr, depths, seed)
        per_seed[str(seed)] = {"DT": error_row(y_te, dt.predict(x_te)),
                               "XGB": error_row(y_te, xgb.predict(x_te))}
    return {"per_seed": per_seed, "mean": _summary(per_seed, np.mean),
            "std": _summary(per_seed, lambda v: np.std(v, ddof=1))}

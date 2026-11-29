"""De-duplicated re-evaluation, PR-AUC and block latency of the analysis (host only; M2, M5)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.metrics import average_precision_score

import analysis_stats as st
import common
import preprocess as pp
import train

XDP_DROP, XDP_PASS = 1, 2
REPLAY_GROUND_TRUTH = common.DEFAULT_OUT / "realtime" / "20261129-050425_ext0_ALL_replay.json"


def dedup(splits: pp.KernelSplits, verdicts: dict[str, np.ndarray]) -> dict[str, Any]:
    """Kernel-model errors on the test rows that have no exact 10-feature duplicate in train.

    Args:
        splits: Kernel splits.
        verdicts: Deployed integer-model verdicts per mode (analysis_rows.kernel_verdicts).

    Returns:
        {"n": rows kept, "n_ddos": DDoS rows kept, "models": {model: {f1, fp, fn, fpr}}}.
    """
    seen = {row.tobytes() for row in np.ascontiguousarray(splits.x_train, dtype=np.float64)}
    test = np.ascontiguousarray(splits.x_test, dtype=np.float64)
    keep = np.array([row.tobytes() not in seen for row in test], dtype=bool)
    return {"n": int(keep.sum()), "n_ddos": int((splits.y_test[keep] == 1).sum()),
            "models": {m: st.error_row(splits.y_test[keep], v[keep]) for m, v in verdicts.items()}}


def pr_auc(splits: pp.KernelSplits, depths: tuple[int, int]) -> dict[str, float]:
    """PR-AUC (average precision, DDoS positive) of the float DT and XGB on the test split.

    Args:
        splits: Kernel splits.
        depths: (DT depth, XGB depth).

    Returns:
        {"DT": ap, "XGB": ap}.
    """
    scores = {"DT": train.fit_dt(splits, depths[0]).predict_proba(splits.x_test)[:, 1],
              "XGB": train.fit_xgb(splits, depths[1]).predict_proba(splits.x_test)[:, 1]}
    return {m: float(average_precision_score(splits.y_test, s)) for m, s in scores.items()}


def block_latency(path: Path = REPLAY_GROUND_TRUTH,
                  block_after: int = common.DEFAULT_BLOCK_AFTER) -> dict[str, Any] | None:
    """Packets that passed before each blocked replayed source was blocked.

    The replay ground truth lists the XDP action of every packet per flow, in send order. A
    source is blocked at the block_after-th flow whose packets were dropped; the packets that
    returned XDP_PASS up to that flow's first drop passed the filter first.

    Args:
        path: Replay ground-truth JSON (None is returned if it does not exist).
        block_after: Malicious flows that block a source.

    Returns:
        {"sources": {source: packets passed}, "median": m, "max": x}; or None without the file.
    """
    if not path.is_file():
        return None
    per_source: dict[str, list[list[int]]] = {}
    for flow in json.loads(path.read_text(encoding="utf-8")):
        per_source.setdefault(flow["src_ip"], []).append(flow["retvals"])
    passed: dict[str, int] = {}
    for src, flows in per_source.items():
        dropped = [i for i, rv in enumerate(flows) if XDP_DROP in rv]
        if len(dropped) < block_after:
            continue
        last = dropped[block_after - 1]
        passed[src] = (sum(rv.count(XDP_PASS) for rv in flows[:last])
                       + flows[last][:flows[last].index(XDP_DROP)].count(XDP_PASS))
    values = sorted(passed.values())
    if not values:
        return {"sources": {}, "median": None, "max": None}
    return {"sources": passed, "median": values[len(values) // 2], "max": values[-1]}

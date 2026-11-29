"""Evidence tables for the report: baselines, ablation, seeds, duplicates, subgroups, FPR.

Run ``script/analysis.py`` after ``train.py``; it reads the deployed depths from
``kernel_model.json`` and writes ``outputs/metrics/analysis.json`` and ``analysis.md``.
"""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any

from sklearn.tree import export_text

import analysis_extra as ax
import analysis_rows as ar
import analysis_stats as st
import common
import preprocess as pp
import train

log = logging.getLogger(__name__)

LIVE_FLOWS_PER_MIN = 118  # CLAUDE.md 3.6: live client rate measured in the lab
ROUND_DIGITS = 6


def plain(obj: Any) -> Any:
    """Convert numpy scalars to Python and round floats.

    Args:
        obj: Nested dict/list of numbers and strings.

    Returns:
        The same structure with floats rounded to ROUND_DIGITS.
    """
    if isinstance(obj, dict):
        return {str(k): plain(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [plain(v) for v in obj]
    if hasattr(obj, "item"):
        obj = obj.item()
    return round(obj, ROUND_DIGITS) if isinstance(obj, float) else obj


def table(header: list[str], rows: list[list[Any]]) -> str:
    """Render a Markdown table.

    Args:
        header: Column titles.
        rows: Cell values.

    Returns:
        Markdown text.
    """
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join("n/a" if c is None else str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


def _seed_rows(seeds: dict[str, Any]) -> list[list[Any]]:
    """Rows of the seed table: one per seed, then mean and std.

    Args:
        seeds: The "seeds" section.

    Returns:
        Table rows.
    """
    rows = [[s, r["DT"]["f1"], r["DT"]["fpr"], r["XGB"]["f1"], r["XGB"]["fpr"]]
            for s, r in seeds["per_seed"].items()]
    rows += [[k, *(seeds[k][m][x] for m in ("DT", "XGB") for x in ("f1", "fpr"))]
             for k in ("mean", "std")]
    return rows


def _model_sections(res: dict[str, Any]) -> list[str]:
    """Markdown of the model tables (depth, ablation, seeds).

    Args:
        res: Rounded analysis dict.

    Returns:
        Markdown parts.
    """
    return ["## DT by depth\n", table(
        ["depth", "val F1", "test F1", "FP", "FN", "FPR", "nodes"],
        [[k, v["val_f1"], v["test_f1"], v["fp"], v["fn"], v["fpr"], v["nodes"]]
         for k, v in res["dt_by_depth"].items()]),
        "## Feature ablation (test)\n", table(
            ["features", "model", "F1", "FP", "FN", "FPR"],
            [[g, m, r["f1"], r["fp"], r["fn"], r["fpr"]]
             for g, ms in res["ablation"].items() for m, r in ms.items()]),
        "## Split-seed variance (test)\n",
        table(["seed", "DT F1", "DT FPR", "XGB F1", "XGB FPR"], _seed_rows(res["seeds"]))]


def _latency_parts(latency: dict[str, Any] | None) -> list[str]:
    """Markdown of the block-latency section (empty if the replay file is absent).

    Args:
        latency: Output of analysis_extra.block_latency.

    Returns:
        Markdown parts.
    """
    if latency is None:
        return []
    return ["## Packets passed before a replayed source was blocked\n",
            table(["source", "packets passed"], [[s, n] for s, n in latency["sources"].items()]),
            f"Median {latency['median']}, max {latency['max']} (ground truth of the committed "
            "live replay; outputs/realtime/20261129-050425_ext0_ALL_replay.json).\n"]


def render(res: dict[str, Any], rate: int) -> str:
    """Markdown version of the analysis dict.

    Args:
        res: Rounded analysis dict.
        rate: Live flows per minute used for the operating table.

    Returns:
        Markdown document.
    """
    d = res["deployed_depths"]
    parts = ["# Analysis tables\n", f"Deployed depths: DT {d['dt']}, XGB {d['xgb']}.\n"]
    parts += _model_sections(res)
    parts += ["## Test rows with an exact duplicate in train\n", table(
        ["features", "overall", "BENIGN", "DDoS"],
        [[k, v["overall"], v["BENIGN"], v["DDoS"]] for k, v in res["duplicates"].items()]),
        "## Kernel-model detection by subgroup (DDoS rows: share detected; BENIGN rows: share "
        "falsely flagged)\n",
        table(["group", "n", "DT", "XGB", "ALL"],
              [[k, v["n"], v["DT"], v["XGB"], v["ALL"]] for k, v in res["subgroups"].items()]),
        "DDoS test rows by Fwd Packet Length Max\n",
        table(["Fwd Packet Length Max", "rows"],
              [[k, v] for k, v in res["test_ddos_max_values"].items()]),
        "## Test rows without a train duplicate (deployed integer model)\n",
        f"n = {res['dedup']['n']} rows ({res['dedup']['n_ddos']} DDoS).\n",
        table(["model", "F1", "FP", "FN", "FPR"],
              [[m, r["f1"], r["fp"], r["fn"], r["fpr"]]
               for m, r in res["dedup"]["models"].items()]),
        "## PR-AUC (float models, test)\n",
        table(["model", "PR-AUC"], [[m, v] for m, v in res["pr_auc"].items()]),
        *_latency_parts(res["block_latency"]),
        "## Operating point\n", table(
            ["model", "FPR", "false flow drops / hour"],
            [[m, v["fpr"], v["false_flow_drops_per_hour"]] for m, v in res["operating"].items()]),
        f"False flow drops per hour = FPR x {rate} flows/min x 60; this assumes the live benign "
        "traffic follows the dataset's benign distribution. A Malicious verdict drops only its own "
        "5-tuple; a source block needs block_after false positives from one source within the "
        "escalation window.\n",
        "## Pure-Python evaluator\n",
        f"Median of {ar.EVAL_PASSES} passes over the first {ar.EVAL_ROWS} test rows: "
        f"{res['python_eval_us']} us per classification (kmodel.dt_verdict and "
        "kmodel.xgb_margin), to compare with the kernel timings in "
        "outputs/kernel/timing_stats.json (ns).\n",
        "## Deployed-depth DT\n", "```\n" + res["dt_text"] + "```\n"]
    return "\n".join(parts)


def main(argv: list[str] | None = None) -> int:
    """Compute and write the analysis tables.

    Args:
        argv: Command-line arguments (default sys.argv).

    Returns:
        0 on success.
    """
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--csv", type=Path, default=common.DEFAULT_CSV)
    ap.add_argument("--out", type=Path, default=common.DEFAULT_OUT)
    ap.add_argument("--models-dir", type=Path, default=common.MODELS_DIR)
    ap.add_argument("--live-flows-per-min", type=int, default=LIVE_FLOWS_PER_MIN,
                    help="live client rate (default: 118, measured in CLAUDE.md 3.6)")
    args = ap.parse_args(argv)
    common.setup_logging(args.out)
    kdict = ar.load_kernel(args.models_dir)
    depths = ar.deployed_depths(kdict)
    splits, _ = pp.preprocess(args.csv)
    verdicts = ar.kernel_verdicts(kdict, splits.x_test)
    tree = train.fit_dt(splits, depths[0])
    res = {"deployed_depths": {"dt": depths[0], "xgb": depths[1]},
           "dt_by_depth": st.dt_by_depth(splits), "ablation": st.ablation(splits, depths),
           "seeds": st.seed_variance(splits, depths), "duplicates": ar.duplicates(splits),
           **ar.subgroups(splits, verdicts),
           "operating": ar.operating(splits, verdicts, args.live_flows_per_min),
           "dedup": ax.dedup(splits, verdicts), "pr_auc": ax.pr_auc(splits, depths),
           "block_latency": ax.block_latency(),
           "python_eval_us": ar.python_eval_us(kdict, splits.x_test),
           "dt_text": export_text(tree, feature_names=splits.feature_names)}
    res = plain(res)
    metrics = args.out / "metrics"
    metrics.mkdir(parents=True, exist_ok=True)
    text = json.dumps(res, indent=2, allow_nan=False)
    (metrics / "analysis.json").write_text(text, encoding="utf-8")
    (metrics / "analysis.md").write_text(render(res, args.live_flows_per_min), encoding="utf-8")
    log.info("wrote %s", metrics / "analysis.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

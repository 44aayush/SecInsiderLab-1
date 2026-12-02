"""Classify a CICFlowMeter flow CSV inside the kernel with the DT and XGBoost models (stdlib only).

Every row becomes the 10 kernel features (csv_features.py); the `classify_test` XDP program
evaluates them through BPF_PROG_TEST_RUN, 1,024 rows per run, and the Python integer model
cross-checks each answer. Only the shared classify code runs: the in-kernel flowmeter and the
blocklist are not used on this path (CICFlowMeter already computed the features).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import os
import struct
import sys
from pathlib import Path
from typing import Any

import bpf_ctl
import kmodel
from agent import _chown
from common import (BPF_OBJ, DEFAULT_OUT, KERNEL_MODEL_PATH, MODE_ALL, MODEL_MODES, N_FEATURES,
                    N_TEST_VECS, setup_logging)
from csv_features import VERDICT_TXT, read_csv, summarize

LOG = logging.getLogger(__name__)
OUT_COLUMNS = ("Src IP", "Src Port", "Dst IP", "Dst Port", "Timestamp", "DT", "XGB", "Result",
               "Label")
DUMMY_FRAME = bytes(64)  # classify_test ignores the packet; it reads test_vecs[test_idx]
PIN_PREFIX = f"{bpf_ctl.BPFFS_ROOT}/lab4_csv_"
HASH_BLOCK = 1 << 20


def _chunk_in_kernel(pin: str, chunk: list[list[int]]) -> list[tuple[int, int]]:
    """Run classify_test once per vector of a chunk (at most N_TEST_VECS).

    Args:
        pin: Pin root of the loaded object.
        chunk: Kernel vectors.

    Returns:
        (DT verdict, XGB margin) per vector.
    """
    zero = struct.pack("<I", 0).hex(" ")
    lines = [f"map update pinned {pin}/maps/test_idx key hex {zero} value hex {zero}"]
    lines += [f"map update pinned {pin}/maps/test_vecs key hex {struct.pack('<I', i).hex(' ')} "
              f"value hex {struct.pack(f'<{N_FEATURES}q', *x).hex(' ')}"
              for i, x in enumerate(chunk)]
    bpf_ctl.batch(lines)
    bpf_ctl.prog_run("classify_test", pin, DUMMY_FRAME, len(chunk))
    res = [e["formatted"]["value"] for e in bpf_ctl.dump("test_results", pin)][:len(chunk)]
    return [(r["dt_verdict"], r["xgb_margin"]) for r in res]


def classify_in_kernel(model: dict[str, Any], xs: list[list[int]]) -> list[tuple[int, int]]:
    """Load the BPF object under a private pin dir, write the model, classify all vectors.

    Args:
        model: Kernel model.
        xs: Kernel vectors.

    Returns:
        (DT verdict, XGB margin) per vector; the pin dir is always removed.
    """
    if not xs:
        return []
    pin = f"{PIN_PREFIX}{os.getpid()}"
    try:
        bpf_ctl.load(BPF_OBJ, pin)
        config = kmodel.config_line(MODE_ALL, model, 0, pin)
        bpf_ctl.batch(kmodel.batch_lines(model, pin) + [config])
        out: list[tuple[int, int]] = []
        for i in range(0, len(xs), N_TEST_VECS):
            out += _chunk_in_kernel(pin, xs[i:i + N_TEST_VECS])
        return out
    finally:
        bpf_ctl.unpin(pin)


def _sha256(path: Path) -> str:
    """Hash a file in blocks.

    Args:
        path: File to hash.

    Returns:
        Hex digest.
    """
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(HASH_BLOCK):
            digest.update(block)
    return digest.hexdigest()


def _parse(argv: list[str] | None) -> argparse.Namespace:
    """Parse the command line.

    Args:
        argv: Arguments without the program name, or None for sys.argv.

    Returns:
        The namespace.
    """
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--csv", type=Path, required=True)
    p.add_argument("--model", type=str.upper, choices=sorted(MODEL_MODES), default="ALL")
    p.add_argument("--model-file", type=Path, default=KERNEL_MODEL_PATH)
    p.add_argument("--out", type=Path, default=DEFAULT_OUT / "live_csv")
    p.add_argument("--name", help="output file stem (default: the CSV stem)")
    return p.parse_args(argv)


def _write(args: argparse.Namespace, metas: list[dict[str, str]], verdicts: dict[str, list[int]],
           summary: dict[str, Any]) -> list[Path]:
    """Write the result CSV and the summary JSON.

    Args:
        args: Parsed command line.
        metas: Meta columns of each classified row.
        verdicts: "DT", "XGB", "final" -> 0/1 lists.
        summary: Summary dict.

    Returns:
        The two files written.
    """
    stem = f"{args.name or args.csv.stem}_{args.model}"
    path, summ_path = args.out / f"{stem}.csv", args.out / f"{stem}_summary.json"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, OUT_COLUMNS)
        writer.writeheader()
        for i, meta in enumerate(metas):
            writer.writerow({**meta, "DT": VERDICT_TXT[verdicts["DT"][i]],
                             "XGB": VERDICT_TXT[verdicts["XGB"][i]],
                             "Result": VERDICT_TXT[verdicts["final"][i]]})
    summ_path.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    return [path, summ_path]


def main(argv: list[str] | None = None) -> int:
    """Classify the CSV in the kernel and write the result CSV and summary JSON.

    Args:
        argv: Arguments without the program name, or None for sys.argv.

    Returns:
        0 on success, 2 for a CSV without the kernel features, 1 if kernel and Python disagree.
    """
    args = _parse(argv)
    setup_logging(args.out)
    try:
        metas, xs, total = read_csv(args.csv)
    except ValueError as exc:
        LOG.error("%s", exc)
        return 2
    model = kmodel.load(args.model_file)
    kern = classify_in_kernel(model, xs)
    agree = sum(k == (kmodel.dt_verdict(model, x), kmodel.xgb_margin(model, x))
                for k, x in zip(kern, xs))
    dts = [d for d, _ in kern]
    xgbs = [kmodel.xgb_verdict(g) for _, g in kern]
    verdicts = {"DT": dts, "XGB": xgbs,
                "final": [kmodel.final_verdict(MODEL_MODES[args.model], d, g)
                          for d, g in zip(dts, xgbs)]}
    summary = {"csv": str(args.csv), "sha256": _sha256(args.csv), "rows_read": total,
               "rows_classified": len(xs), "rows_skipped": total - len(xs), "model": args.model,
               "kernel_python_agreement": agree / len(xs) if xs else 1.0,
               **summarize(verdicts, [m["Label"] for m in metas])}
    files = _write(args, metas, verdicts, summary)
    _chown([args.out, *files])
    LOG.info("classified %d of %d rows, Malicious %d; kernel == python on %d; wrote %s", len(xs),
             total, sum(verdicts["final"]), agree, files[0])
    if agree != len(xs):
        LOG.error("kernel and Python integer model disagree on %d rows", len(xs) - agree)
    return int(agree != len(xs))


if __name__ == "__main__":
    sys.exit(main())

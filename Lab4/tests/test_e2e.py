"""End-to-end check on the full CSV (CLAUDE.md 3.2); run with -m e2e.

LAB4_CSV overrides the CSV path (used only here), e.g. when Lab4/ holds a git-lfs pointer.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

import common
import preprocess as pp

pytestmark = pytest.mark.e2e

LFS_MAGIC = b"version https://git-lfs"
CSV = Path(os.environ.get("LAB4_CSV", common.DEFAULT_CSV))


def _csv_or_skip() -> Path:
    """Return the CSV path, skipping the test when the file is a git-lfs pointer.

    Returns:
        The CSV to preprocess.
    """
    with CSV.open("rb") as handle:
        if handle.read(len(LFS_MAGIC)) == LFS_MAGIC:
            pytest.skip("CSV is a git-lfs pointer; run git lfs pull")
    return CSV


def test_full_csv_counts() -> None:
    """Raw, clean and split counts per class match CLAUDE.md 3.2."""
    splits, s = pp.preprocess(_csv_or_skip())
    assert s["raw_shape"][0] == 225_745 and s["raw_shape"][1] == 79
    assert s["raw_class_counts"] == {"DDoS": 128_027, "BENIGN": 97_718}
    assert s["clean_shape"][0] == 223_082
    assert s["clean_class_counts"] == {"DDoS": 128_014, "BENIGN": 95_068}
    assert s["split_sizes"] == {"train": 156_157, "val": 33_462, "test": 33_463}
    assert splits.x_test.shape == (33_463, common.N_FEATURES)
    assert splits.feature_names == [n for n, _ in common.KERNEL_FEATURES]


def test_full_csv_split_class_counts() -> None:
    """Per-split class counts match CLAUDE.md 3.2."""
    _, s = pp.preprocess(_csv_or_skip())
    counts = s["split_class_counts"]
    assert counts["train"] == {"DDoS": 89_610, "BENIGN": 66_547}
    assert counts["val"] == {"DDoS": 19_202, "BENIGN": 14_260}
    assert counts["test"] == {"DDoS": 19_202, "BENIGN": 14_261}

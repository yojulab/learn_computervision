"""Tests for ch04_modern_sync_augmentation_datacentric."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CH_DIR = Path(__file__).resolve().parent


def _load(name: str):
    spec = spec_from_file_location(name, CH_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_beginner_and_expert():
    b = _load("01_beginner").run_beginner()
    e = _load("02_expert").run_expert()
    assert abs(b["mixed_label_sum"] - 1.0) < 1e-4
    assert b["auto_accept_count"] + b["human_review_count"] == 4
    assert e["mosaic_box_count"] == 4
    assert e["mosaic_mask_pixels"] > 0
    assert abs(e["mixup_label_sum"] - 1.0) < 1e-4
    assert e["dedup_removed"] >= 2
    assert e["outliers_removed"] >= 1
    assert sum(e["triage"].values()) == 20

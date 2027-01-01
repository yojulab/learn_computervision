"""Tests for ch06 sync augmentation, label validation, triage/dedup & WebDataset."""

from __future__ import annotations

import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CH_DIR = Path(__file__).resolve().parent


def _load(name: str):
    spec = spec_from_file_location(f"ch06_{name}", CH_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_ch06_beginner() -> None:
    res = _load("01_beginner").run_beginner()
    assert res["mode"] == "beginner"
    assert res["yolo_invalid_lines_found"] == 3
    assert res["webdataset_shard_samples"] == 8


def test_ch06_expert() -> None:
    res = _load("02_expert").run_expert()
    assert res["mode"] == "expert"
    assert res["mosaic_box_count"] == 4
    assert res["label_validation"]["coco_error_count"] == 0
    assert res["label_validation"]["yolo_valid_files"] == 3
    assert res["label_validation"]["yolo_error_count"] == 3
    dc = res["datacentric_cleaning"]
    assert dc["dedup_removed"] == 3
    assert dc["outliers_removed"] >= 1
    assert res["webdataset_batches"] == [[4, 3, 32, 32], [4, 3, 32, 32]]
    assert (CH_DIR.parent.parent / res["saved_preview"]).exists()


def test_ch06_granular_steps() -> None:
    step_files = sorted(CH_DIR.glob("step*.py"))
    assert len(step_files) == 4
    for path in step_files:
        spec = spec_from_file_location(f"ch06_{path.stem}", path)
        assert spec and spec.loader
        mod = module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        res = mod.run_step()
        assert isinstance(res, dict) and len(res) >= 3
        assert res["step"].startswith("step")
        assert isinstance(res["feature"], str)


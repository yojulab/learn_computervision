"""Tests for ch03 classic augmentation, LabelImg VOC XML ROI crop, and class balancing."""

from __future__ import annotations

import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CH_DIR = Path(__file__).resolve().parent


def _load(name: str):
    spec = spec_from_file_location(f"ch03_{name}", CH_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_ch03_beginner() -> None:
    res = _load("01_beginner").run_beginner()
    assert res["mode"] == "beginner"
    assert res["voc_object_count"] == 5
    assert len(res["roi_crop_shapes"]) == 5


def test_ch03_expert() -> None:
    res = _load("02_expert").run_expert()
    assert res["mode"] == "expert"
    cb = res["class_balance"]
    assert cb["imbalance_ratio"] == 7.0
    assert cb["oversampled_counts"] == {"crack": 14, "normal": 14, "scratch": 14}
    assert cb["undersampled_counts"] == {"crack": 2, "normal": 2, "scratch": 2}
    assert cb["class_weights"]["crack"] > cb["class_weights"]["normal"]
    assert (CH_DIR.parent.parent / res["saved_preview"]).exists()


def test_ch03_granular_steps() -> None:
    step_files = sorted(CH_DIR.glob("step*.py"))
    assert len(step_files) == 4
    for path in step_files:
        spec = spec_from_file_location(f"ch03_{path.stem}", path)
        assert spec and spec.loader
        mod = module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        res = mod.run_step()
        assert isinstance(res, dict) and len(res) >= 3


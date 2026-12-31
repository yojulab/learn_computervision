"""Tests for ch01 classic color, filter, and binarization chapter."""

from __future__ import annotations

import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CH_DIR = Path(__file__).resolve().parent


def _load(name: str):
    spec = spec_from_file_location(f"ch01_{name}", CH_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_ch01_beginner() -> None:
    res = _load("01_beginner").run_beginner()
    assert res["mode"] == "beginner"
    assert res["bgr_channel0_matches_rgb_blue"] is True
    assert 0 <= res["otsu_threshold"] <= 255
    assert 0.0 < res["foreground_ratio"] < 1.0


def test_ch01_expert() -> None:
    res = _load("02_expert").run_expert()
    assert res["mode"] == "expert"
    assert 0.0 <= res["lab_l_range"][0] < res["lab_l_range"][1] <= 100.5
    assert res["edge_preservation"]["bilateral"] >= res["edge_preservation"]["gaussian"]
    assert 0.0 < res["otsu_vs_adaptive_iou"] <= 1.0
    assert (CH_DIR.parent.parent / res["saved_preview"]).exists()


def test_ch01_granular_steps() -> None:
    step_files = sorted(CH_DIR.glob("step*.py"))
    assert len(step_files) == 4
    for path in step_files:
        spec = spec_from_file_location(f"ch01_{path.stem}", path)
        assert spec and spec.loader
        mod = module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        res = mod.run_step()
        assert isinstance(res, dict) and len(res) >= 3


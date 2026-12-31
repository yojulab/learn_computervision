"""Tests for ch01 beginner-low image I/O, BGR/RGB, ROI indexing, canvas drawing, and multi-panel grid."""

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
    assert res["bgr_channel0_equals_rgb_blue"] is True
    assert res["roi_mean"] + res["roi_inverted_mean"] > 250.0
    assert (CH_DIR.parent.parent / res["visual_output"]).exists()


def test_ch01_expert() -> None:
    res = _load("02_expert").run_expert()
    assert res["mode"] == "expert"
    assert len(res["primary_shape"]) == 3
    assert res["roi_stats"]["shape"] == [44, 44, 3]
    assert (CH_DIR.parent.parent / res["visual_output"]).exists()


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
        assert isinstance(res, dict)
        assert "visual_output" in res
        assert (CH_DIR.parent.parent / res["visual_output"]).exists()

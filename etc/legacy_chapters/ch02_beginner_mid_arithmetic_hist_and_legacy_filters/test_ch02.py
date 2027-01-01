"""Tests for ch02 beginner-mid arithmetic, histogram stretching, dual embossing, and cartoon filters."""

from __future__ import annotations

import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CH_DIR = Path(__file__).resolve().parent


def _load(name: str):
    spec = spec_from_file_location(f"ch02_{name}", CH_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_ch02_beginner() -> None:
    res = _load("01_beginner").run_beginner()
    assert res["mode"] == "beginner"
    assert res["saturated_mean"] > res["overflow_mean"]
    assert res["stretched_std"] > res["low_contrast_std"]
    assert (CH_DIR.parent.parent / res["visual_output"]).exists()


def test_ch02_expert() -> None:
    res = _load("02_expert").run_expert()
    assert res["mode"] == "expert"
    assert res["stretch_std_gain"] > 0.0
    assert res["emboss_stats"]["max_mean"] >= res["emboss_stats"]["out1_mean"]
    assert (CH_DIR.parent.parent / res["visual_output"]).exists()


def test_ch02_granular_steps() -> None:
    step_files = sorted(CH_DIR.glob("step*.py"))
    assert len(step_files) == 4
    for path in step_files:
        spec = spec_from_file_location(f"ch02_{path.stem}", path)
        assert spec and spec.loader
        mod = module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        res = mod.run_step()
        assert isinstance(res, dict)
        assert "visual_output" in res
        assert (CH_DIR.parent.parent / res["visual_output"]).exists()

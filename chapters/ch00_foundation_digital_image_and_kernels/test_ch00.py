"""Tests for ch00 foundation digital image principles and 2D convolution kernels."""

from __future__ import annotations

import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CH_DIR = Path(__file__).resolve().parent


def _load(name: str):
    spec = spec_from_file_location(f"ch00_{name}", CH_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_ch00_beginner() -> None:
    res = _load("01_beginner").run_beginner()
    assert res["mode"] == "beginner"
    assert res["strong_pixel_boundary_steps"] > 0
    assert res["illumination_reflectance_max_err"] < 1e-2
    assert res["quantize_4bit_psnr_db"] > res["quantize_2bit_psnr_db"]
    assert res["emboss_std"] > 0.0


def test_ch00_expert() -> None:
    res = _load("02_expert").run_expert()
    assert res["mode"] == "expert"
    assert res["simultaneous_contrast_patch_diff"] == 0.0
    assert res["antialias_std"] < res["naive_alias_std"]
    assert res["kernel_stats"]["quantized_unique_levels"] <= 4
    assert 0.0 < res["cartoon_edge_keep_ratio"] < 1.0
    assert (CH_DIR.parent.parent / res["saved_preview"]).exists()


def test_ch00_granular_steps() -> None:
    step_files = sorted(CH_DIR.glob("step*.py"))
    assert len(step_files) == 4
    for path in step_files:
        spec = spec_from_file_location(f"ch00_{path.stem}", path)
        assert spec and spec.loader
        mod = module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        res = mod.run_step()
        assert isinstance(res, dict) and len(res) >= 3


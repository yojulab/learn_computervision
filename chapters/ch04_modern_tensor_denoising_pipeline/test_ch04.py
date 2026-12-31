"""Tests for ch04 modern 16-bit HDR tensor pipeline and denoising chapter."""

from __future__ import annotations

import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CH_DIR = Path(__file__).resolve().parent


def _load(name: str):
    spec = spec_from_file_location(f"ch04_{name}", CH_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_ch04_beginner() -> None:
    res = _load("01_beginner").run_beginner()
    assert res["mode"] == "beginner"
    assert res["hdr16_dtype"] == "uint16"
    assert res["percentile_contrast_std"] > res["naive_contrast_std"]
    assert res["nchw_shape"][1] == 3


def test_ch04_expert() -> None:
    res = _load("02_expert").run_expert()
    assert res["mode"] == "expert"
    assert res["dynamic_bins_naive_vs_toned"][1] > res["dynamic_bins_naive_vs_toned"][0]
    assert res["haar_psnr"] > res["noisy_psnr"]
    assert res["nlm_psnr"] > res["noisy_psnr"]
    assert (CH_DIR.parent.parent / res["saved_preview"]).exists()


def test_ch04_granular_steps() -> None:
    step_files = sorted(CH_DIR.glob("step*.py"))
    assert len(step_files) == 4
    for path in step_files:
        spec = spec_from_file_location(f"ch04_{path.stem}", path)
        assert spec and spec.loader
        mod = module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        res = mod.run_step()
        assert isinstance(res, dict) and len(res) >= 3
        assert res["step"].startswith("step")
        assert isinstance(res["feature"], str)


"""Tests for ch03_modern_tensor_pipeline_restoration."""

import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CH_DIR = Path(__file__).resolve().parent


def _load(name: str):
    spec = spec_from_file_location(name, CH_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_beginner_and_expert():
    b = _load("01_beginner").run_beginner()
    e = _load("02_expert").run_expert()
    assert b["nchw_shape"][1] == 3
    assert b["bbox_roundtrip_err"] < 1e-4
    assert e["haar_psnr"] >= e["noisy_psnr"]
    assert 0.0 <= e["haar_ssim"] <= 1.0
    assert e["bbox_roundtrip_err"] < 1e-4
    assert e["sam_roi_iou"] > 0.5

"""Tests for ch05 modern foundation ROI, deep matching, and letterbox chapter."""

from __future__ import annotations

import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CH_DIR = Path(__file__).resolve().parent


def _load(name: str):
    spec = spec_from_file_location(f"ch05_{name}", CH_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_ch05_beginner() -> None:
    res = _load("01_beginner").run_beginner()
    assert res["mode"] == "beginner"
    assert 0.0 < res["prompt_mask_ratio"] < 1.0
    assert res["letterbox_output_hw"] == [128, 128]
    assert res["bbox_roundtrip_err"] < 1e-4


def test_ch05_expert() -> None:
    res = _load("02_expert").run_expert()
    assert res["mode"] == "expert"
    assert res["sam_prompt_roi_iou"] >= 0.4
    assert res["matching_precision"]["lightglue_sinkhorn"] >= res["matching_precision"]["classic_nn"]
    assert res["bbox_roundtrip_err"] < 1e-4
    assert (CH_DIR.parent.parent / res["saved_preview"]).exists()


def test_ch05_granular_steps() -> None:
    step_files = sorted(CH_DIR.glob("step*.py"))
    assert len(step_files) == 4
    for path in step_files:
        spec = spec_from_file_location(f"ch05_{path.stem}", path)
        assert spec and spec.loader
        mod = module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        res = mod.run_step()
        assert isinstance(res, dict) and len(res) >= 3
        assert res["step"].startswith("step")
        assert isinstance(res["feature"], str)


"""Tests for ch02 classic edge, morphology, contour, and homography chapter."""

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
    assert res["sobel_edge_pixels"] > 0
    assert res["laplacian_edge_pixels"] > 0
    assert res["contour_components"] >= 1
    assert res["homography_reproj_err"] < 1e-4
    assert res["hough_detected_lines"] >= 1


def test_ch02_expert() -> None:
    res = _load("02_expert").run_expert()
    assert res["mode"] == "expert"
    assert res["canny_edge_pixels"] > 0
    assert res["morph_counts"]["dilated"] > res["morph_counts"]["eroded"]
    assert res["contour_count"] >= 1
    assert res["hough_detected_lines"] >= 1
    assert res["ransac_inliers"] >= 28
    assert res["inlier_reproj_err"] < 1.0
    assert (CH_DIR.parent.parent / res["saved_preview"]).exists()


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
        assert isinstance(res, dict) and len(res) >= 3


"""Tests for ch02_classic_edge_morphology_homography."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

CH_DIR = Path(__file__).resolve().parent


def _load(name: str):
    spec = spec_from_file_location(name, CH_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_beginner_and_expert():
    b = _load("01_beginner").run_beginner()
    e = _load("02_expert").run_expert()
    assert b["edge_pixels"] > 0
    assert b["homography_reproj_err"] < 1e-3
    assert e["canny_edge_pixels"] > 0
    assert e["ransac_inliers"] >= 25
    assert e["inlier_reproj_err"] < 1.5
    assert 0.0 < e["warped_nonzero_ratio"] < 1.0

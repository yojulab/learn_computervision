"""Tests for ch01_classic_color_filter_binarization."""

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
    assert isinstance(b, dict) and isinstance(e, dict)
    assert 0 <= b["otsu_threshold"] <= 255
    assert 0.0 < b["foreground_ratio"] < 1.0
    assert 0 <= e["otsu_threshold"] <= 255
    assert e["otsu_between_var"] > 0.0
    assert e["latency_ms"] >= 0.0
    assert 0.0 < e["adaptive_fg_ratio"] < 1.0

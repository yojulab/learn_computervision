"""이미지 전처리 & 컴퓨터 비전 기초 (learn_cv_preprocessing) 전역 설정 및 경로 상수."""

from __future__ import annotations

import os
import random
import subprocess
import sys
from pathlib import Path

import numpy as np

os.environ.setdefault("MPLBACKEND", "Agg")

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
SAMPLES_DIR = Path(os.getenv("DATA_DIR", str(DATA_DIR / "samples")))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", str(REPO_ROOT / "output")))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def set_seed(seed: int = 42) -> None:
    """재현성을 위해 random 및 NumPy 시드를 고정합니다."""
    random.seed(seed)
    np.random.seed(seed)


def ensure_samples() -> Path:
    """샘플 데이터가 없으면 data/generate_samples.py를 자동 실행하여 생성합니다."""
    marker = SAMPLES_DIR / "part_lowlight.png"
    coco_marker = SAMPLES_DIR / "annotations" / "coco_instances.json"
    video_marker = SAMPLES_DIR / "conveyor_3s.mp4"
    if not (marker.exists() and coco_marker.exists() and video_marker.exists()):
        gen_script = DATA_DIR / "generate_samples.py"
        if gen_script.exists():
            subprocess.run([sys.executable, str(gen_script)], cwd=str(REPO_ROOT), check=True)
    return SAMPLES_DIR

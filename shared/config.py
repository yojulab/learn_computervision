"""이미지 전처리 & 컴퓨터 비전 기초 (learn_cv_preprocessing) 전역 설정 및 경로 상수."""

from __future__ import annotations

import os
import random
import subprocess
import sys
from pathlib import Path

import numpy as np

# Docker/Colab 등 화면(GUI)이 없는 환경에서도 Matplotlib이 오류 없이 동작하도록 Agg 백엔드 지정
os.environ.setdefault("MPLBACKEND", "Agg")

# 현재 파일(shared/config.py)의 부모의 부모 폴더를 저장소 루트로 계산합니다.
REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
# 환경변수 DATA_DIR / OUTPUT_DIR로 경로를 덮어쓸 수 있어 컨테이너 마운트 환경에 유연합니다.
SAMPLES_DIR = Path(os.getenv("DATA_DIR", str(DATA_DIR / "samples")))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", str(REPO_ROOT / "output")))
# 산출물 저장 폴더가 없으면 미리 생성해 두어 개별 스크립트의 저장 실패를 예방합니다.
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def set_seed(seed: int = 42) -> None:
    """재현성을 위해 random 및 NumPy 시드를 고정합니다."""
    # 동일한 난수 시드를 사용하면 증강·샘플링·테스트 결과를 언제든 똑같이 재현할 수 있습니다.
    random.seed(seed)
    np.random.seed(seed)


def ensure_samples() -> Path:
    """샘플 데이터가 없으면 data/generate_samples.py를 자동 실행하여 생성합니다."""
    # 핵심 대표 파일 3종(이미지, COCO JSON, 동영상)이 모두 있어야 준비 완료로 간주합니다.
    marker = SAMPLES_DIR / "part_lowlight.png"
    coco_marker = SAMPLES_DIR / "annotations" / "coco_instances.json"
    video_marker = SAMPLES_DIR / "conveyor_3s.mp4"
    if not (marker.exists() and coco_marker.exists() and video_marker.exists()):
        gen_script = DATA_DIR / "generate_samples.py"
        if gen_script.exists():
            # 현재 실행 중인 Python 인터프리터(sys.executable)로 생성기를 호출합니다.
            subprocess.run([sys.executable, str(gen_script)], cwd=str(REPO_ROOT), check=True)
    return SAMPLES_DIR

"""이미지 전처리 & 컴퓨터 비전 기초 (learn_cv_preprocessing) 공통 모듈 패키지."""

# 경로·시드·샘플 자동 생성 유틸리티를 패키지 최상위에서 바로 가져올 수 있게 재노출합니다.
from shared.config import DATA_DIR, OUTPUT_DIR, REPO_ROOT, SAMPLES_DIR, ensure_samples, set_seed
# 헤드리스(GUI 창 없는 환경)에서 안전하게 이미지를 변환·저장·시각화하는 유틸리티입니다.
from shared.viz_utils import (
    bgr_to_rgb,
    draw_labeled_boxes,
    gray_to_rgb,
    save_comparison_grid,
    save_image,
)

# `from shared import *` 사용 시 외부에 공개할 심볼 목록입니다.
__all__ = [
    "REPO_ROOT",
    "DATA_DIR",
    "SAMPLES_DIR",
    "OUTPUT_DIR",
    "set_seed",
    "ensure_samples",
    "bgr_to_rgb",
    "gray_to_rgb",
    "save_image",
    "save_comparison_grid",
    "draw_labeled_boxes",
]

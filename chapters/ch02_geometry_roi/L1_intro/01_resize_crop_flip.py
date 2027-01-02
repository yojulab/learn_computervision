# %% [markdown]
# # 01. 리사이즈 · 크롭 · 대칭 반전 (Resize, Crop, Flip)
#
# 기하 변환의 가장 기본이 되는 **보간법(INTER_NEAREST / INTER_LINEAR / INTER_CUBIC)** 별 리사이즈,
# NumPy 슬라이싱 기반 관심영역(ROI) 크롭, 그리고 좌우/상하 반전(`cv2.flip`)을 실습합니다.

# %%
from __future__ import annotations

import sys
from pathlib import Path

# 저장소 루트를 찾아 sys.path에 추가해 공통 모듈(shared.*)을 임포트합니다.
_start = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd().resolve()
REPO_ROOT = next((p for p in (_start, *_start.parents) if (p / "shared").is_dir()), _start)
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cv2

from shared.config import OUTPUT_DIR, SAMPLES_DIR, ensure_samples
from shared.viz_utils import save_comparison_grid


ensure_samples()
out_dir = OUTPUT_DIR / "ch02_geometry_roi" / "01_resize_crop_flip"
out_dir.mkdir(parents=True, exist_ok=True)

img = cv2.imread(str(SAMPLES_DIR / "part_lowlight.png"), cv2.IMREAD_COLOR)
if img is None:
    raise FileNotFoundError("part_lowlight.png 이미지를 읽을 수 없습니다.")

h, w = img.shape[:2]
print(f"원본 크기: w={w}, h={h}")

# %%
# 축소(INTER_AREA 권장) 후 다시 확대하여 보간법별 계단 현상/선명도 차이 비교
# OpenCV의 dsize 인자는 (가로 width, 세로 height) 순서로 넘겨야 합니다.
small = cv2.resize(img, (128, 96), interpolation=cv2.INTER_AREA)
up_nearest = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
up_linear = cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
up_cubic = cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)

# NumPy 슬라이싱은 [y1:y2, x1:x2] 순서이며, .copy()로 원본과 메모리를 분리합니다.
roi = img[130:220, 140:230].copy()
flip_h = cv2.flip(img, 1)  # flipCode=1: 좌우 반전
flip_v = cv2.flip(img, 0)  # flipCode=0: 상하 반전

# %%
# 보간법 비교는 Red cap 경계 영역 확대본으로 시각화
y1, y2, x1, x2 = 125, 225, 130, 230
interp_grid = save_comparison_grid(
    images=[
        img[y1:y2, x1:x2],
        up_nearest[y1:y2, x1:x2],
        up_linear[y1:y2, x1:x2],
        up_cubic[y1:y2, x1:x2],
    ],
    titles=["Original Zoom", "INTER_NEAREST", "INTER_LINEAR", "INTER_CUBIC"],
    out_path=out_dir / "comparison_interpolation.png",
    suptitle="Ch02-01: Resize Interpolation Methods (Zoomed ROI)",
    cols=4,
)

basic_grid = save_comparison_grid(
    images=[img, roi, flip_h, flip_v],
    titles=["Original", "ROI Crop (90x90)", "Flip Horizontal (1)", "Flip Vertical (0)"],
    out_path=out_dir / "comparison_crop_flip.png",
    suptitle="Ch02-01: Crop & Flip Operations",
    cols=4,
)
print(f"[완료] 보간법 비교 저장: {interp_grid}")
print(f"[완료] 크롭/반전 비교 저장: {basic_grid}")

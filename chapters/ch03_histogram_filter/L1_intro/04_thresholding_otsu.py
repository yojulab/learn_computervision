# %% [markdown]
# # 04. 이진화: 전역 임계값 · Otsu · Adaptive Thresholding
#
# 불균일 조명과 반사광이 존재하는 제조 부품 이미지(`part_lowlight.png`)에서
# 고정 임계값(Global Binary), **Otsu 자동 임계값**, **Adaptive Mean**, **Adaptive Gaussian**
# 이진화의 분리 품질을 비교합니다.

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
import numpy as np

from shared.config import OUTPUT_DIR, SAMPLES_DIR, ensure_samples
from shared.viz_utils import save_comparison_grid


ensure_samples()
out_dir = OUTPUT_DIR / "ch03_histogram_filter" / "04_thresholding_otsu"
out_dir.mkdir(parents=True, exist_ok=True)

img_bgr = cv2.imread(str(SAMPLES_DIR / "part_lowlight.png"), cv2.IMREAD_COLOR)
if img_bgr is None:
    raise FileNotFoundError("part_lowlight.png 이미지를 읽을 수 없습니다.")
gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
# 이진화 전 5x5 가우시안 블러로 미세 잡음을 줄이면 경계선이 훨씬 깔끔하게 분리됩니다.
blur = cv2.GaussianBlur(gray, (5, 5), 0)

# %%
# Otsu는 히스토그램 분산이 최소가 되는 최적 임계값을 자동으로 찾아줍니다.
_, th_fixed = cv2.threshold(blur, 127, 255, cv2.THRESH_BINARY)
otsu_val, th_otsu = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
# Adaptive 이진화는 blockSize(홀수) 주변 평균/가중평균에서 C를 뺀 값을 지역 임계값으로 씁니다.
th_adapt_mean = cv2.adaptiveThreshold(
    blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, blockSize=21, C=6
)
th_adapt_gauss = cv2.adaptiveThreshold(
    blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, blockSize=21, C=6
)

total = gray.size
print(f"Otsu 자동 결정 임계값 T = {otsu_val:.1f}")
for name, mask in [
    ("Fixed(127)", th_fixed),
    (f"Otsu({otsu_val:.0f})", th_otsu),
    ("AdaptMean", th_adapt_mean),
    ("AdaptGauss", th_adapt_gauss),
]:
    fg_pct = (int(np.count_nonzero(mask)) / total) * 100.0
    print(f"  {name:<12}: 흰색 픽셀 비율 {fg_pct:5.2f}%")

grid_path = save_comparison_grid(
    images=[gray, th_fixed, th_otsu, th_adapt_mean, th_adapt_gauss],
    titles=[
        "Original Gray",
        "Fixed T=127",
        f"Otsu (T={otsu_val:.0f})",
        "Adaptive Mean (21, 6)",
        "Adaptive Gauss (21, 6)",
    ],
    out_path=out_dir / "comparison_thresholding.png",
    suptitle="Ch03-04: Global vs Otsu vs Adaptive Thresholding",
    cols=5,
)
print(f"[완료] 이진화 비교 저장: {grid_path}")

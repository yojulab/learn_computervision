"""ch01 Step 03: 전역 히스토그램 평활화(HE) vs 타일 분할 CLAHE 국소 대비 개선 비교.

기능 목적:
    1. Salt & Pepper 노이즈를 1차 정리한 PCB 휘도 영상에 전역 히스토그램 평활화(HE)를 적용합니다.
    2. 영상을 4×4 타일로 분할해 각 타일의 히스토그램 빈도를 클립 리미트(`clip_limit=2.0`)로 제한한 뒤
       누적 분포 함수(CDF)를 재분배하는 CLAHE(Contrast Limited Adaptive Histogram Equalization)를 적용합니다.
    3. 전역 표준편차뿐만 아니라 좌측 암부/우측 명부 국소 영역의 동적 범위 개선 효과를 정량 비교합니다.

핵심 수식/원리:
    - 전역 HE: T(k) = round( 255 · (CDF(k) - CDF_min) / (N - CDF_min) )
      → 영상 전체 밝기를 고르게 펴지만 불균일 조명에서는 암부 노이즈가 과증폭될 수 있습니다.
    - CLAHE: 타일별 히스토그램에서 limit = clip_limit × (N_tile / 256) 초과분을 모든 빈에 균등 재분배하여
      과도한 대비 증폭(Noise Amplification)을 억제하면서 국소 미세 대비를 끌어올립니다.

기존 코드와의 연결점:
    - `01_beginner.py`의 `hist_equalize()`와 `02_expert.py`의 `clahe_enhance()` 함수를 독립 비교 스크립트로 분리했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import median_filter

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def hist_equalize(gray: np.ndarray) -> np.ndarray:
    """전역 누적 분포 함수(CDF)를 이용한 히스토그램 평활화(HE)를 수행합니다."""
    u8 = np.clip(gray, 0, 255).astype(np.uint8)
    hist, _ = np.histogram(u8.ravel(), bins=256, range=(0, 256))
    cdf = hist.cumsum().astype(np.float64)
    cdf = (cdf - cdf.min()) / max(cdf.max() - cdf.min(), 1.0)
    return np.clip(cdf[u8] * 255.0, 0, 255).astype(np.uint8)


def clahe_enhance(gray: np.ndarray, tiles: int = 4, clip_limit: float = 2.0) -> np.ndarray:
    """타일 분할 및 히스토그램 클리핑을 적용한 적응형 평활화(CLAHE)를 수행합니다."""
    u8 = np.clip(gray, 0, 255).astype(np.uint8)
    h, w = u8.shape
    out = np.zeros_like(u8)
    th, tw = h // tiles, w // tiles
    for ty in range(tiles):
        for tx in range(tiles):
            y0, y1 = ty * th, (ty + 1) * th if ty < tiles - 1 else h
            x0, x1 = tx * tw, (tx + 1) * tw if tx < tiles - 1 else w
            patch = u8[y0:y1, x0:x1]
            hist, _ = np.histogram(patch.ravel(), bins=256, range=(0, 256))
            limit = max(1.0, clip_limit * patch.size / 256.0)
            excess = np.maximum(hist - limit, 0.0).sum()
            clipped = np.minimum(hist, limit) + (excess / 256.0)
            cdf = np.cumsum(clipped)
            cdf = (cdf - cdf.min()) / max(cdf.max() - cdf.min(), 1e-6)
            out[y0:y1, x0:x1] = np.clip(cdf[patch] * 255.0, 0, 255).astype(np.uint8)
    return out


def run_step() -> dict:
    """ch01 Step 03 독립 실습을 실행하고 HE vs CLAHE 대비 통계를 반환합니다."""
    seed_everything(42)

    # [1단계] PCB 영상 로드, 휘도 변환 및 Median 전처리로 임펄스 노이즈 억제
    rgb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    gray = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.float32)
    clean_gray = median_filter(gray, size=3)

    # [2단계] 전역 HE vs 타일(4x4, clip_limit=2.0) CLAHE 적용
    he_img = hist_equalize(clean_gray)
    clahe_img = clahe_enhance(clean_gray, tiles=4, clip_limit=2.0)

    # [3단계] 좌측 암부(0:w//2)와 우측 명부(w//2:w)의 국소 표준편차 비교
    half_w = clean_gray.shape[1] // 2

    # [4단계] 전역 HE vs 타일 CLAHE 영상 및 히스토그램 분포 패널 시각화 저장
    out_path = plot_and_show_panels(
        [
            {"title": "1. Median-Cleaned Input", "image": clean_gray, "cmap": "gray"},
            {"title": "2. Global HE", "image": he_img, "cmap": "gray"},
            {"title": "3. Tile CLAHE (4x4, 2.0)", "image": clahe_img, "cmap": "gray"},
            {"title": "4. Input Histogram", "hist_gray": clean_gray},
            {"title": "5. Global HE Histogram", "hist_gray": he_img},
            {"title": "6. CLAHE Histogram", "hist_gray": clahe_img},
        ],
        out_name="ch04_step03_he_vs_clahe.png",
        suptitle="ch04 Step 03: Global Histogram Equalization vs Tile CLAHE",
    )

    return {
        "step": "step03_histogram_he_vs_clahe",
        "feature": "Global Histogram Equalization (HE) vs Tile-based CLAHE contrast enhancement",
        "source_image": "data/raw_8bit/pcb_uneven_light.png",
        "input_std": round(float(clean_gray.std()), 3),
        "he_contrast_std": round(float(he_img.std()), 3),
        "clahe_contrast_std": round(float(clahe_img.std()), 3),
        "left_dark_half_std": {
            "input": round(float(clean_gray[:, :half_w].std()), 3),
            "he": round(float(he_img[:, :half_w].std()), 3),
            "clahe": round(float(clahe_img[:, :half_w].std()), 3),
        },
        "right_bright_half_std": {
            "input": round(float(clean_gray[:, half_w:].std()), 3),
            "he": round(float(he_img[:, half_w:].std()), 3),
            "clahe": round(float(clahe_img[:, half_w:].std()), 3),
        },
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch01 Step 03: Histogram Equalization vs CLAHE", run_step())

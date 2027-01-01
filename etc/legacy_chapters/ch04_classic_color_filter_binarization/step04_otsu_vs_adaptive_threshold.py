"""ch01 Step 04: 전역 Otsu 이진화 vs 지역 평균 적응형 이진화(Adaptive Thresholding) 비교.

기능 목적:
    1. 좌우 조명 구배가 뚜렷한 PCB 영상에서 클래스 간 분산(Between-class Variance)을 최대화하는
       단일 임계값 T*를 탐색하는 전역 Otsu 이진화를 수행합니다.
    2. 각 픽셀 주변 15×15 윈도우의 지역 평균에서 상수 C(5.0)를 뺀 동적 임계값을 적용하는
       적응형 이진화(Adaptive Mean Thresholding)를 수행합니다.
    3. 좌측 어두운 영역과 우측 밝은 영역에서 두 이진화 방식의 전경 검출 비율 및 IoU 차이를 분석합니다.

핵심 수식/원리:
    - Otsu 클래스 간 분산: σ_B^2(t) = ω_0(t)·ω_1(t)·[μ_0(t) - μ_1(t)]^2  (최대화하는 t 탐색)
    - 적응형 평균 임계화: B(y, x) = 1 if I(y, x) > (Mean_{w×w}(y, x) - C) else 0
      → 배경 조명이 서서히 변해도 국소 대비만으로 전경 패드와 배선을 안정적으로 분리합니다.

기존 코드와의 연결점:
    - `01_beginner.py`의 `otsu_threshold()` 개념과 `02_expert.py`의 벡터화 `otsu_threshold_vec()`,
      `adaptive_mean_threshold()`, `_iou()` 비교 흐름을 독립 실행 모듈로 구성했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import median_filter, uniform_filter

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def otsu_threshold_vec(gray: np.ndarray) -> tuple[int, float]:
    """누적 확률과 누적 평균을 벡터화해 클래스 간 분산을 최대화하는 Otsu 임계값을 찾습니다."""
    u8 = np.clip(gray, 0, 255).astype(np.uint8)
    hist, _ = np.histogram(u8.ravel(), bins=256, range=(0, 256))
    prob = hist.astype(np.float64) / max(u8.size, 1)
    omega = np.cumsum(prob)
    mu = np.cumsum(prob * np.arange(256))
    mu_t = mu[-1]
    denom = omega * (1.0 - omega)
    sigma_b2 = np.where(denom > 1e-9, ((mu_t * omega - mu) ** 2) / np.maximum(denom, 1e-9), 0.0)
    best_t = int(np.argmax(sigma_b2))
    return best_t, float(sigma_b2[best_t])


def adaptive_mean_threshold(gray: np.ndarray, window: int = 15, c: float = 5.0) -> np.ndarray:
    """지역 윈도우 평균 대비 상수 C 이상 어둡지 않은 픽셀을 전경(1)으로 분리합니다."""
    local_mean = uniform_filter(gray.astype(np.float32), size=window, mode="reflect")
    return (gray.astype(np.float32) > (local_mean - c)).astype(np.uint8)


def binary_iou(mask_a: np.ndarray, mask_b: np.ndarray) -> float:
    inter = float(np.sum((mask_a > 0) & (mask_b > 0)))
    union = float(np.sum((mask_a > 0) | (mask_b > 0)))
    return inter / max(union, 1.0)


def run_step() -> dict:
    """ch01 Step 04 독립 실습을 실행하고 Otsu vs Adaptive 이진화 비교 지표를 반환합니다."""
    seed_everything(42)

    # [1단계] 불균일 조명 PCB 영상 로드 및 3x3 미디언 노이즈 제거
    rgb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    gray = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.float32)
    clean_gray = median_filter(gray, size=3)

    # [2단계] 전역 Otsu 이진화 vs 지역 평균 적응형 이진화 수행
    otsu_t, otsu_var = otsu_threshold_vec(clean_gray)
    otsu_mask = (clean_gray >= otsu_t).astype(np.uint8)
    adapt_mask = adaptive_mean_threshold(clean_gray, window=15, c=5.0)

    # [3단계] 좌측 암부 vs 우측 명부 전경 비율 및 두 마스크 간 IoU 계산
    half_w = clean_gray.shape[1] // 2
    otsu_left = round(float(otsu_mask[:, :half_w].mean()), 4)
    otsu_right = round(float(otsu_mask[:, half_w:].mean()), 4)
    adp_left = round(float(adapt_mask[:, :half_w].mean()), 4)
    adp_right = round(float(adapt_mask[:, half_w:].mean()), 4)

    # [4단계] 전역 Otsu vs 지역 적응형 이진화 비교 패널 시각화 저장
    out_path = plot_and_show_panels(
        [
            {"title": "1. Cleaned PCB Gray", "image": clean_gray, "cmap": "gray"},
            {"title": f"2. Global Otsu (T={otsu_t})", "image": otsu_mask > 0, "cmap": "gray"},
            {"title": "3. Adaptive Mean (w=15, C=5)", "image": adapt_mask > 0, "cmap": "gray"},
            {"title": "4. Mask Difference (XOR)", "image": (otsu_mask ^ adapt_mask) > 0, "cmap": "magma"},
            {"title": "5. Cleaned Intensity Hist", "hist_gray": clean_gray},
            {
                "title": "6. Dark(L) vs Bright(R) FG Ratio",
                "x": ["Otsu-L", "Otsu-R", "Adp-L", "Adp-R"],
                "y": [otsu_left, otsu_right, adp_left, adp_right],
                "kind": "bar",
            },
        ],
        out_name="ch04_step04_otsu_vs_adaptive.png",
        suptitle="ch04 Step 04: Global Otsu vs Local Adaptive Mean Thresholding",
    )

    return {
        "step": "step04_otsu_vs_adaptive_threshold",
        "feature": "Global Otsu thresholding vs Local Adaptive Mean thresholding on uneven lighting",
        "source_image": "data/raw_8bit/pcb_uneven_light.png",
        "otsu_threshold": otsu_t,
        "otsu_between_class_var": round(otsu_var, 3),
        "otsu_fg_ratio_total": round(float(otsu_mask.mean()), 4),
        "otsu_fg_ratio_left_dark": otsu_left,
        "otsu_fg_ratio_right_bright": otsu_right,
        "adaptive_fg_ratio_total": round(float(adapt_mask.mean()), 4),
        "adaptive_fg_ratio_left_dark": adp_left,
        "adaptive_fg_ratio_right_bright": adp_right,
        "otsu_vs_adaptive_iou": round(binary_iou(otsu_mask, adapt_mask), 4),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch01 Step 04: Global Otsu vs Adaptive Thresholding", run_step())

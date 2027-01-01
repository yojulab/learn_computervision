"""ch00 Step 02: 픽셀 경계 변화량 분석 및 나이퀴스트 표본화·에일리어싱 비교.

기능 목적:
    1. `Edge_detection_betweenPixel_01.png`와 `02.png` 도식 영상에서 인접 픽셀 간 수평 변화량(|Δx|)을 계산해
       이산 격자 위에서 에지(Edge)가 형성되는 경계 픽셀 수를 확인합니다.
    2. 고주파 정현파 줄무늬(주기 5 px)를 저역통과 필터 없이 단순 서브샘플링할 때 발생하는
       에일리어싱(Aliasing)과 가우시안 안티에일리어싱 적용 후 다운샘플링 결과를 표준편차로 비교합니다.

핵심 수식/원리:
    - 수평 차분 에지 강도: |Δ_x I(y, x)| = |I(y, x+1) - I(y, x)|
    - 나이퀴스트-섀넌 표본화 정리(Nyquist-Shannon Sampling Theorem): f_s ≥ 2 · f_max 조건을
      만족하지 못하면 고주파 성분이 저주파 위조 패턴(Aliasing)으로 접혀 들어옵니다(Fold-over).
    - 안티에일리어싱(Anti-Aliasing): 다운샘플링 전 가우시안 저역통과 필터(G_σ * I)로 f_max를 낮춥니다.

기존 코드와의 연결점:
    - `01_beginner.py`의 `Edge_detection_betweenPixel_01.png` 경계 스텝 탐지를 `02.png`까지 확장했습니다.
    - `02_expert.py`의 `_nyquist_aliasing_demo()` 함수의 에일리어싱 vs 안티에일리어싱 비교 실험을 독립 실행합니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import gaussian_filter

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def measure_pixel_boundary_steps(rel_path: str, threshold: float = 25.0) -> tuple[list[int], int, float]:
    """RGB 영상의 회색조 수평 차분을 계산해 강한 픽셀 경계 수와 최대 변화량을 반환합니다."""
    img = load_rgb_image(rel_path)
    gray = img.mean(axis=2).astype(np.float32)
    grad_x = np.abs(np.diff(gray, axis=1))
    strong_steps = int((grad_x > threshold).sum())
    max_grad = float(grad_x.max()) if grad_x.size else 0.0
    return list(img.shape), strong_steps, max_grad


def _build_nyquist_arrays(stride: int = 4, sigma: float = 1.4) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """고주파 줄무늬 원본, 단순 서브샘플링, 가우시안 안티에일리어싱 서브샘플링 배열을 생성합니다."""
    h, w = 128, 128
    xx = np.arange(w, dtype=np.float32)
    # 주기 5픽셀의 고주파 줄무늬 생성 (f = 0.2 cycles/px, stride=4 시 f_s = 0.25 < 2*0.2 = 0.4 → 에일리어싱 발생)
    high_freq = 127.5 + 127.5 * np.sin(2.0 * np.pi * xx / 5.0)
    stripe = np.broadcast_to(high_freq[None, :], (h, w)).astype(np.float32)

    naive_sub = stripe[::stride, ::stride]
    aa_smooth = gaussian_filter(stripe, sigma=sigma)
    aa_sub = aa_smooth[::stride, ::stride]
    return stripe, naive_sub, aa_sub


def run_nyquist_experiment(stride: int = 4, sigma: float = 1.4) -> dict[str, float]:
    """고주파 줄무늬 패턴에서 단순 서브샘플링 vs 가우시안 안티에일리어싱 표준편차를 비교합니다."""
    _, naive_sub, aa_sub = _build_nyquist_arrays(stride=stride, sigma=sigma)

    naive_diff_std = float(np.std(np.diff(naive_sub, axis=1)))
    aa_diff_std = float(np.std(np.diff(aa_sub, axis=1)))
    reduction_pct = ((naive_diff_std - aa_diff_std) / max(naive_diff_std, 1e-8)) * 100.0
    return {
        "stride": stride,
        "antialias_sigma": sigma,
        "naive_alias_std": round(naive_diff_std, 4),
        "antialias_std": round(aa_diff_std, 4),
        "aliasing_reduction_pct": round(reduction_pct, 2),
    }


def run_step() -> dict:
    """ch00 Step 02 독립 실습을 실행하고 정량 지표를 반환합니다."""
    seed_everything(42)

    # [1단계] 픽셀 간 에지 경계 도식 01, 02의 수평 경계 변화량 비교
    shape_01, steps_01, max_g_01 = measure_pixel_boundary_steps("data/images/Edge_detection_betweenPixel_01.png")
    shape_02, steps_02, max_g_02 = measure_pixel_boundary_steps("data/images/Edge_detection_betweenPixel_02.png")

    # [2단계] 고주파 줄무늬 패턴 단순 서브샘플링(에일리어싱) vs 가우시안 안티에일리어싱 비교
    nyquist_metrics = run_nyquist_experiment(stride=4, sigma=1.4)

    # [3단계] 실제 도식·차분맵·나이퀴스트 에일리어싱 다중 패널 시각화 저장
    img_01 = load_rgb_image("data/images/Edge_detection_betweenPixel_01.png")
    img_02 = load_rgb_image("data/images/Edge_detection_betweenPixel_02.png")
    grad_x_01 = np.abs(np.diff(img_01.mean(axis=2).astype(np.float32), axis=1))
    stripe, naive_sub, aa_sub = _build_nyquist_arrays(stride=4, sigma=1.4)

    out_path = plot_and_show_panels(
        [
            {"title": "1. Pixel Boundary 01", "image": img_01},
            {"title": "2. Pixel Boundary 02", "image": img_02},
            {"title": "3. Horizontal |dx| Edge Map", "image": grad_x_01, "cmap": "magma"},
            {"title": "4. High-Freq Stripe (T=5px)", "image": stripe, "cmap": "gray"},
            {"title": "5. Naive Subsample (Aliased)", "image": naive_sub, "cmap": "gray"},
            {"title": "6. Gaussian AA Subsample", "image": aa_sub, "cmap": "gray"},
        ],
        out_name="ch03_step02_nyquist_aliasing.png",
        suptitle="ch03 Step 02: Pixel Boundary Gradients & Nyquist Anti-Aliasing",
    )

    return {
        "step": "step02_sampling_nyquist_aliasing",
        "feature": "Pixel boundary gradient analysis & Nyquist anti-aliasing comparison",
        "source_images": [
            "data/images/Edge_detection_betweenPixel_01.png",
            "data/images/Edge_detection_betweenPixel_02.png",
        ],
        "edge_01_shape": shape_01,
        "edge_01_strong_steps": steps_01,
        "edge_01_max_diff": round(max_g_01, 3),
        "edge_02_shape": shape_02,
        "edge_02_strong_steps": steps_02,
        "edge_02_max_diff": round(max_g_02, 3),
        **nyquist_metrics,
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch00 Step 02: Sampling, Nyquist & Aliasing", run_step())

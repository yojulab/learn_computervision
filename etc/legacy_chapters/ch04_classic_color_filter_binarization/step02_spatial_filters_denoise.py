"""ch01 Step 02: 가우시안 + Salt & Pepper 복합 노이즈에 대한 4종 공간 필터 비교.

기능 목적:
    1. 가우시안 열잡음과 Salt & Pepper 임펄스 노이즈가 동시에 섞인 PCB 영상(`pcb_uneven_light.png`)에
       Mean(평균), Gaussian(가우시안), Median(중앙값), Bilateral(에지 보존 양방향) 필터를 적용합니다.
    2. 임펄스 노이즈 제거에 강한 Median 기준선 대비 각 필터의 PSNR과
       Sobel 그래디언트 기반 에지 보존 에너지(Edge Energy)를 정량 비교합니다.

핵심 수식/원리:
    - Mean / Gaussian: 선형 저역통과 필터 → Salt & Pepper 극단치(0 또는 255)가 주변으로 번지며 에지가 흐려집니다.
    - Median: 비선형 순서 통계 필터 → 임펄스 이상치를 완전히 제거하면서 계단 에지를 유지합니다.
    - Bilateral: 공간 거리 가중치 W_s(Δx) × 밝기 차이 가중치 W_r(ΔI)의 곱으로 경계 너머 픽셀 가중치를 0에 가깝게 억제합니다.

기존 코드와의 연결점:
    - `01_beginner.py`의 Mean/Gaussian/Median 3종 필터와 `02_expert.py`의 `bilateral_filter_2d()` 및
      `_edge_energy()` 비교 로직을 독립 실행 스크립트로 구성했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import gaussian_filter, median_filter, sobel, uniform_filter

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def bilateral_filter_2d(
    img: np.ndarray, radius: int = 2, sigma_s: float = 1.5, sigma_r: float = 25.0
) -> np.ndarray:
    """공간 가중치와 밝기 범위 가중치를 결합해 에지를 보존하며 노이즈를 완화합니다."""
    center = img.astype(np.float32)
    padded = np.pad(center, radius, mode="reflect")
    h, w = center.shape
    num = np.zeros((h, w), dtype=np.float32)
    den = np.zeros((h, w), dtype=np.float32)
    inv_s2 = 1.0 / (2.0 * sigma_s**2)
    inv_r2 = 1.0 / (2.0 * sigma_r**2)

    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            shifted = padded[radius + dy : radius + dy + h, radius + dx : radius + dx + w]
            w_spatial = np.exp(-(dy * dy + dx * dx) * inv_s2)
            diff = shifted - center
            w_range = np.exp(-(diff * diff) * inv_r2)
            weight = w_spatial * w_range
            num += weight * shifted
            den += weight
    return num / np.maximum(den, 1e-6)


def psnr_db(ref: np.ndarray, est: np.ndarray) -> float:
    mse = float(np.mean((ref.astype(np.float32) - est.astype(np.float32)) ** 2))
    return 99.0 if mse < 1e-9 else float(20.0 * np.log10(255.0 / np.sqrt(mse)))


def edge_energy(img: np.ndarray) -> float:
    """Sobel 수평/수직 그래디언트 크기의 평균으로 잔여 에지 선명도를 측정합니다."""
    gx = sobel(img.astype(np.float32), axis=1)
    gy = sobel(img.astype(np.float32), axis=0)
    return float(np.mean(np.hypot(gx, gy)))


def run_step() -> dict:
    """ch01 Step 02 독립 실습을 실행하고 4종 공간 필터의 성능을 비교 반환합니다."""
    seed_everything(42)

    # [1단계] 복합 노이즈가 포함된 PCB 영상 로드 및 휘도 변환
    rgb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    gray = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.float32)

    # [2단계] 4종 공간 필터 적용 (Mean, Median, Median→Gaussian, Median→Bilateral)
    mean_f = uniform_filter(gray, size=3)
    med_f = median_filter(gray, size=3)
    gauss_raw = gaussian_filter(gray, sigma=1.0)
    gauss_after_med = gaussian_filter(med_f, sigma=1.0)
    bilat_after_med = bilateral_filter_2d(med_f, radius=2, sigma_s=1.5, sigma_r=25.0)

    # [3단계] 노이즈 감소 표준편차, Median 기준 PSNR, 에지 보존 에너지 측정
    edge_mean = round(edge_energy(mean_f), 3)
    edge_gauss = round(edge_energy(gauss_after_med), 3)
    edge_med = round(edge_energy(med_f), 3)
    edge_bilat = round(edge_energy(bilat_after_med), 3)

    # [4단계] 4종 공간 필터 결과 및 에지 보존 에너지 비교 패널 시각화 저장
    out_path = plot_and_show_panels(
        [
            {"title": "1. Noisy Input Gray", "image": gray, "cmap": "gray"},
            {"title": "2. Mean 3x3 Filter", "image": mean_f, "cmap": "gray"},
            {"title": "3. Median 3x3 Filter", "image": med_f, "cmap": "gray"},
            {"title": "4. Gaussian after Median", "image": gauss_after_med, "cmap": "gray"},
            {"title": "5. Bilateral after Median", "image": bilat_after_med, "cmap": "gray"},
            {
                "title": "6. Edge Energy Comparison",
                "x": ["Mean", "Gauss", "Median", "Bilat"],
                "y": [edge_mean, edge_gauss, edge_med, edge_bilat],
                "kind": "bar",
            },
        ],
        out_name="ch04_step02_spatial_filters.png",
        suptitle="ch04 Step 02: Mean / Gaussian / Median / Bilateral Denoising",
    )

    return {
        "step": "step02_spatial_filters_denoise",
        "feature": "4 spatial filters comparison (Mean, Gaussian, Median, Bilateral)",
        "source_image": "data/raw_8bit/pcb_uneven_light.png",
        "raw_edge_energy": round(edge_energy(gray), 3),
        "filter_std": {
            "raw": round(float(gray.std()), 3),
            "mean": round(float(mean_f.std()), 3),
            "gaussian_raw": round(float(gauss_raw.std()), 3),
            "median": round(float(med_f.std()), 3),
            "gaussian_after_median": round(float(gauss_after_med.std()), 3),
            "bilateral_after_median": round(float(bilat_after_med.std()), 3),
        },
        "psnr_vs_median_db": {
            "mean": round(psnr_db(med_f, mean_f), 3),
            "gaussian_after_median": round(psnr_db(med_f, gauss_after_med), 3),
            "bilateral_after_median": round(psnr_db(med_f, bilat_after_med), 3),
        },
        "edge_preservation_energy": {
            "mean": edge_mean,
            "gaussian_after_median": edge_gauss,
            "median": edge_med,
            "bilateral_after_median": edge_bilat,
        },
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch01 Step 02: Spatial Denoising Filters", run_step())

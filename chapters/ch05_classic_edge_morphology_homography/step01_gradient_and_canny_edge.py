"""ch02 Step 01: Sobel(1차 미분)·Laplacian(2차 미분) 및 Canny 4단계 에지 검출 비교.

기능 목적:
    1. 금속 결함 검사 영상(`defect_plate.png`)에서 1차 미분 기반 Sobel 그래디언트 크기와
       2차 미분 기반 Laplacian 에지 픽셀 수를 측정합니다.
    2. Canny 에지 검출의 4단계 파이프라인(① 가우시안 스무딩 → ② 그래디언트 크기·방향 계산 →
       ③ 비최대 억제(NMS) 세선화 → ④ 이중 임계 히스테리시스 연결)을 단계별로 분해해
       각 단계를 통과하는 에지 픽셀 수 변화를 확인합니다.

핵심 수식/원리:
    - Sobel 1차 미분: G = sqrt(G_x^2 + G_y^2),  θ = atan2(G_y, G_x) mod 180°
    - Laplacian 2차 미분: ∇^2 I = ∂^2 I / ∂x^2 + ∂^2 I / ∂y^2 (영교차 또는 크기 임계로 에지 검출)
    - Canny NMS: 그래디언트 법선 방향(0°, 45°, 90°, 135°) 인접 두 픽셀보다 클 때만 국소 최대로 유지(1-pixel 두께)
    - Canny 히스테리시스: G ≥ T_high 는 강한 에지로 즉시 확정, T_low ≤ G < T_high 는 강한 에지와 8-연결될 때만 보존

기존 코드와의 연결점:
    - `01_beginner.py`의 Sobel/Laplacian 임계 카운트와 `02_expert.py`의 `canny_edge_detector()`를
      4단계 중간 산출물이 모두 보이도록 계측형 함수로 분해했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import binary_dilation, gaussian_filter, laplace, sobel

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def canny_four_stages(
    gray: np.ndarray, sigma: float = 1.1, low_ratio: float = 0.12, high_ratio: float = 0.28
) -> dict[str, object]:
    """Canny 4단계(Smoothing → Gradient → NMS → Hysteresis)를 분해 실행하고 단계별 통계를 반환합니다."""
    # [1단계] 가우시안 스무딩으로 미세 열잡음 억제
    smooth = gaussian_filter(gray.astype(np.float32), sigma=sigma)

    # [2단계] Sobel 1차 미분 기반 그래디언트 크기 및 방향각(0~180°) 계산
    gx, gy = sobel(smooth, axis=1), sobel(smooth, axis=0)
    mag = np.hypot(gx, gy)
    angle = np.rad2deg(np.arctan2(gy, gx)) % 180.0

    # [3단계] 비최대 억제(Non-Maximum Suppression)로 굵은 에지를 1픽셀 두께로 세선화
    h, w = mag.shape
    nms = np.zeros_like(mag)
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            a = angle[y, x]
            if (0 <= a < 22.5) or (157.5 <= a <= 180):
                q, r = mag[y, x + 1], mag[y, x - 1]
            elif 22.5 <= a < 67.5:
                q, r = mag[y + 1, x - 1], mag[y - 1, x + 1]
            elif 67.5 <= a < 112.5:
                q, r = mag[y + 1, x], mag[y - 1, x]
            else:
                q, r = mag[y - 1, x - 1], mag[y + 1, x + 1]
            if mag[y, x] >= q and mag[y, x] >= r:
                nms[y, x] = mag[y, x]

    # [4단계] 이중 임계값(T_high, T_low) 및 히스테리시스 연결
    high = float(nms.max()) * high_ratio
    low = float(nms.max()) * low_ratio
    strong = nms >= high
    weak = (nms >= low) & ~strong
    edges = strong.copy()
    while True:
        grown = edges | (weak & binary_dilation(edges, np.ones((3, 3))))
        if np.array_equal(grown, edges):
            break
        edges = grown

    return {
        "smooth_std": round(float(smooth.std()), 3),
        "raw_gradient_above_low_pixels": int((mag >= low).sum()),
        "nms_nonzero_pixels": int((nms > 0.0).sum()),
        "nms_above_low_pixels": int((nms >= low).sum()),
        "strong_seed_pixels": int(strong.sum()),
        "weak_candidate_pixels": int(weak.sum()),
        "hysteresis_final_pixels": int(edges.sum()),
        "nms_map": nms,
        "final_edges": edges,
    }


def run_step() -> dict:
    """ch02 Step 01 독립 실습을 실행하고 에지 검출기별 픽셀 수 비교를 반환합니다."""
    seed_everything(42)

    # [1단계] 결함 검사 플레이트 로드 및 회색조 변환
    plate = load_rgb_image("data/raw_8bit/defect_plate.png")
    gray = plate.mean(axis=2).astype(np.float32)

    # [2단계] Sobel(1차 미분) 및 Laplacian(2차 미분) 에지 추출
    sobel_mag = np.hypot(sobel(gray, axis=1), sobel(gray, axis=0))
    lap_mag = np.abs(laplace(gray))

    # [3단계] Canny 4단계 분해 실행
    canny_res = canny_four_stages(gray, sigma=1.1, low_ratio=0.12, high_ratio=0.28)
    nms_map = canny_res.pop("nms_map")
    final_edges = canny_res.pop("final_edges")

    # [4단계] 1차/2차 미분 및 Canny 단계별 에지 다중 패널 시각화 저장
    out_path = plot_and_show_panels(
        [
            {"title": "1. Input Defect Plate", "image": plate},
            {"title": "2. Sobel Gradient |G|", "image": sobel_mag, "cmap": "magma"},
            {"title": "3. Laplacian |∇²I|", "image": lap_mag, "cmap": "magma"},
            {"title": "4. Canny NMS Thinned", "image": (nms_map > 0), "cmap": "gray"},
            {"title": "5. Canny Hysteresis Final", "image": final_edges, "cmap": "gray"},
            {
                "title": "6. Canny Stage Pixel Drop",
                "x": ["Grad>=L", "NMS>=L", "Strong", "Final"],
                "y": [
                    canny_res["raw_gradient_above_low_pixels"],
                    canny_res["nms_above_low_pixels"],
                    canny_res["strong_seed_pixels"],
                    canny_res["hysteresis_final_pixels"],
                ],
                "kind": "bar",
            },
        ],
        out_name="ch05_step01_gradient_canny.png",
        suptitle="ch05 Step 01: Sobel / Laplacian & Canny 4-Stage Edge Detection",
    )

    return {
        "step": "step01_gradient_and_canny_edge",
        "feature": "Sobel/Laplacian derivatives & Canny 4-stage edge pixel progression",
        "source_image": "data/raw_8bit/defect_plate.png",
        "image_shape": list(plate.shape),
        "sobel_edge_pixels_gt80": int((sobel_mag > 80.0).sum()),
        "laplacian_edge_pixels_gt40": int((lap_mag > 40.0).sum()),
        "canny_stages": canny_res,
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch02 Step 01: Gradient & Canny 4-Stage Edge", run_step())

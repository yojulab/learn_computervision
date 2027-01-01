"""ch02 Step 04: 레거시 카툰 필터 비교(`etc/legacy_codes/blurrings_median.py` 원형 충실 재현).

기능 목적:
    1. `etc/legacy_codes/blurrings_median.py`의 두 가지 윤곽선 추출 방식을 그대로 재현·비교합니다:
       - `edges1`: `Canny(img, 100, 200)` 결과를 반전(`bitwise_not`)한 **얇은 에지(`cartoon1`)**
       - `edges2`: `medianBlur(5)` 후 `adaptiveThreshold(ADAPTIVE_THRESH_MEAN_C, blockSize=7, C=7)`로 만든 **두꺼운 윤곽선(`cartoon2`)**
    2. 에지 보존 스무딩 `cv2.edgePreservingFilter`의 두 플래그를 비교합니다:
       - `flags=1 (RECURS_FILTER)`: 재귀 필터링 — 빠르고 부드러운 색면 평탄화
       - `flags=2 (NORMCONV_FILTER)`: 정규화 합성곱 — 에지를 더 날카롭게 보존(레거시 기본 선택)
    3. OpenCV 미설치 최소 환경에서도 NumPy/SciPy(`median_filter`, `uniform_filter`, `sobel`) 폴백으로
       동일한 얇은 에지 vs 두꺼운 에지 카툰 효과를 재현합니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import gaussian_filter, median_filter, sobel, uniform_filter

from shared.cv_backend import backend_name, get_cv2, plot_and_show_panels, show_image
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def _edge_preserving_fallback(rgb: np.ndarray, sigma_s: float = 3.0, sigma_r: float = 0.25) -> np.ndarray:
    """OpenCV edgePreservingFilter 미지원 환경용 경량 에지 보존 평탄화 폴백."""
    # 중앙값 필터로 임펄스 노이즈를 제거한 뒤 색차 가중치 블렌딩 수행
    med = np.stack([median_filter(rgb[..., c], size=3) for c in range(3)], axis=-1).astype(np.float32)
    gauss = np.stack([gaussian_filter(med[..., c], sigma=max(sigma_s / 24.0, 1.0)) for c in range(3)], axis=-1)
    diff = np.linalg.norm(med - gauss, axis=-1, keepdims=True) / 255.0
    alpha = np.exp(-(diff * diff) / max(2.0 * sigma_r * sigma_r, 1e-4))
    out = alpha * gauss + (1.0 - alpha) * med
    return np.clip(out, 0, 255).astype(np.uint8)


def build_legacy_cartoon_variants(rgb: np.ndarray) -> dict[str, np.ndarray]:
    """blurrings_median.py 원형 파이프라인(thin edges1 vs thick edges2, RECURS vs NORMCONV)을 실행합니다."""
    cv2 = get_cv2()
    if cv2 is not None:
        # OpenCV는 BGR 기준 edgePreservingFilter를 권장하므로 BGR로 변환해 레거시 원형과 일치시킴
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        edges1 = cv2.bitwise_not(cv2.Canny(bgr, 100, 200))
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        gray_med = cv2.medianBlur(gray, 5)
        edges2 = cv2.adaptiveThreshold(
            gray_med, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 7, 7
        )
        dst_recurs_bgr = cv2.edgePreservingFilter(bgr, flags=1, sigma_s=64, sigma_r=0.25)
        dst_normconv_bgr = cv2.edgePreservingFilter(bgr, flags=2, sigma_s=64, sigma_r=0.25)

        cartoon1_bgr = cv2.bitwise_and(dst_normconv_bgr, dst_normconv_bgr, mask=edges1)
        cartoon2_bgr = cv2.bitwise_and(dst_normconv_bgr, dst_normconv_bgr, mask=edges2)

        return {
            "edges1_thin": edges1,
            "edges2_thick": edges2,
            "dst_recurs": cv2.cvtColor(dst_recurs_bgr, cv2.COLOR_BGR2RGB),
            "dst_normconv": cv2.cvtColor(dst_normconv_bgr, cv2.COLOR_BGR2RGB),
            "cartoon1_thin": cv2.cvtColor(cartoon1_bgr, cv2.COLOR_BGR2RGB),
            "cartoon2_thick": cv2.cvtColor(cartoon2_bgr, cv2.COLOR_BGR2RGB),
        }

    # NumPy / SciPy 폴백 (동일한 얇은 에지 vs 두꺼운 adaptive 에지 구조 재현)
    gray = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.float32)
    smooth_g = gaussian_filter(gray, sigma=1.0)
    grad_mag = np.hypot(sobel(smooth_g, axis=1), sobel(smooth_g, axis=0))
    edges1 = np.where(grad_mag < 95.0, 255, 0).astype(np.uint8)  # 얇은 고강도 에지 반전

    gray_med = median_filter(gray, size=5)
    local_mean = uniform_filter(gray_med, size=7, mode="reflect")
    edges2 = np.where(gray_med > (local_mean - 7.0), 255, 0).astype(np.uint8)  # 두꺼운 적응형 윤곽선

    dst_recurs = _edge_preserving_fallback(rgb, sigma_s=64.0, sigma_r=0.35)
    dst_normconv = _edge_preserving_fallback(rgb, sigma_s=40.0, sigma_r=0.25)

    cartoon1 = np.where(edges1[..., None] > 0, dst_normconv, 0).astype(np.uint8)
    cartoon2 = np.where(edges2[..., None] > 0, dst_normconv, 0).astype(np.uint8)

    return {
        "edges1_thin": edges1,
        "edges2_thick": edges2,
        "dst_recurs": dst_recurs,
        "dst_normconv": dst_normconv,
        "cartoon1_thin": cartoon1,
        "cartoon2_thick": cartoon2,
    }


def run_step() -> dict:
    """ch02 Step 04 독립 실습을 실행하고 카툰/에지보존 비교 결과를 반환합니다."""
    seed_everything(42)

    plate = load_rgb_image("data/raw_8bit/defect_plate.png")
    res = build_legacy_cartoon_variants(plate)

    # RECURS vs NORMCONV 차이 및 얇은/두꺼운 에지 마스크 검은 선 비율 계산
    recurs_vs_normconv_mae = float(
        np.mean(np.abs(res["dst_recurs"].astype(np.float32) - res["dst_normconv"].astype(np.float32)))
    )
    thin_line_ratio = float(np.mean(res["edges1_thin"] == 0))
    thick_line_ratio = float(np.mean(res["edges2_thick"] == 0))

    out_path = plot_and_show_panels(
        [
            {"title": "Original Plate", "image": plate},
            {"title": "edgePreserving (RECURS)", "image": res["dst_recurs"]},
            {"title": "edgePreserving (NORMCONV)", "image": res["dst_normconv"]},
            {"title": "Thin Edges (Canny Inv)", "image": res["edges1_thin"], "cmap": "gray"},
            {"title": "Cartoon1 (Thin Edges)", "image": res["cartoon1_thin"]},
            {"title": "Cartoon2 (Thick Adaptive)", "image": res["cartoon2_thick"]},
        ],
        out_name="ch02_step04_cartoon_edges.png",
        suptitle="ch02 Step 04: Legacy Cartoon (Thin vs Thick Edges & RECURS vs NORMCONV)",
    )
    imshow_meta = show_image(
        "ch02 Step 04 - Cartoon2 Thick Edges",
        res["cartoon2_thick"],
        out_name="ch02_step04_cartoon2_only.png",
    )

    return {
        "step": "step04_legacy_cartoon_thin_vs_thick_edges",
        "feature": "Legacy blurrings_median.py Canny-thin vs median+adaptive-thick cartoon & RECURS/NORMCONV",
        "backend": backend_name(),
        "source_image": "data/raw_8bit/defect_plate.png",
        "thin_edge_ink_ratio": round(thin_line_ratio, 4),
        "thick_edge_ink_ratio": round(thick_line_ratio, 4),
        "recurs_vs_normconv_mae": round(recurs_vs_normconv_mae, 3),
        "cartoon1_mean": round(float(res["cartoon1_thin"].mean()), 2),
        "cartoon2_mean": round(float(res["cartoon2_thick"].mean()), 2),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
        "imshow_saved_path": imshow_meta["saved_path"],
    }


if __name__ == "__main__":
    print_report("ch02 Step 04: Legacy Cartoon Thin vs Thick Edges", run_step())

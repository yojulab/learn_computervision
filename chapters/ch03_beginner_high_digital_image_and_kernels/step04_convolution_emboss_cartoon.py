"""ch00 Step 04: 2D 합성곱 엠보싱(+128 오프셋), 샤프닝 및 중앙값 블러 기반 카툰 필터.

기능 목적:
    1. OpenCV(`cv2.filter2D`)가 설치된 환경에서는 OpenCV를, 최소 환경에서는 SciPy(`scipy.ndimage.convolve`)를
       자동 선택해 2D 공간 합성곱 연산을 실행합니다.
    2. 방향성 미분 기반 3×3 엠보싱 커널(`+128` 오프셋으로 음수 경계값 시각화)과 3×3 샤프닝 커널을 비교합니다.
    3. 중앙값 블러(Median Blur)로 표면 노이즈를 평탄화한 뒤 에지 마스크를 결합하는 카툰(Cartoon) 필터를
       단계별로 분해해 실행합니다.

핵심 수식/원리:
    - 2D 합성곱 / 상관 필터링: O(y, x) = clip( Σ_i Σ_j K(i, j) · I(y + i, x + j) + offset, 0, 255 )
    - 엠보싱 커널 합 = 0 (고주파 변화량 추출) ⇒ +128 오프셋을 더해 중간 회색 배경 위에 양각/음각 표현
    - 샤프닝 커널 합 = 1 (원본 밝기 보존 + 라플라시안 고주파 강조)

기존 코드와의 연결점:
    - `01_beginner.py`의 3×3 엠보싱 합성곱과 `02_expert.py`의 `_apply_kernel_2d()`, `_cartoon_edge_preserving()`을
      하나의 집중 실습 스크립트로 분리했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import convolve, median_filter, sobel

from shared.cv_backend import backend_name, get_cv2, plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def apply_kernel_2d(gray: np.ndarray, kernel: np.ndarray, offset: float = 0.0) -> np.ndarray:
    """OpenCV filter2D 또는 SciPy convolve로 2D 커널을 적용하고 uint8로 클리핑합니다."""
    cv2 = get_cv2()
    if cv2 is not None:
        out = cv2.filter2D(gray.astype(np.float32), -1, kernel.astype(np.float32)) + offset
    else:
        out = convolve(gray.astype(np.float32), kernel.astype(np.float32), mode="nearest") + offset
    return np.clip(out, 0, 255).astype(np.uint8)


def apply_cartoon_pipeline(rgb: np.ndarray, median_size: int = 5) -> tuple[np.ndarray, np.ndarray]:
    """중앙값 블러와 에지 마스크를 결합해 만화풍 에지 보존 평탄화 영상을 생성합니다."""
    cv2 = get_cv2()
    if cv2 is not None:
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        blurred = cv2.medianBlur(gray, median_size)
        edge_mask = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, blockSize=9, C=6
        )
        smooth_rgb = cv2.edgePreservingFilter(rgb, flags=1, sigma_s=45, sigma_r=0.4)
        cartoon = cv2.bitwise_and(smooth_rgb, smooth_rgb, mask=edge_mask)
        return edge_mask, cartoon

    gray = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.float32)
    blurred = median_filter(gray, size=median_size)
    mag = np.hypot(sobel(blurred, axis=1), sobel(blurred, axis=0))
    edge_mask = (mag < 42.0).astype(np.uint8) * 255
    smooth_rgb = np.stack([median_filter(rgb[..., c], size=median_size) for c in range(3)], axis=-1)
    cartoon = np.where(edge_mask[..., None] > 0, smooth_rgb, 0).astype(np.uint8)
    return edge_mask, cartoon


def run_step() -> dict:
    """ch00 Step 04 독립 실습을 실행하고 커널별 출력 통계를 반환합니다."""
    seed_everything(42)

    # [1단계] PCB 영상 로드 및 휘도(Y) 채널 추출
    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    gray = (0.299 * pcb[..., 0] + 0.587 * pcb[..., 1] + 0.114 * pcb[..., 2]).astype(np.float32)

    # [2단계] 엠보싱 커널(+128 오프셋) 및 샤프닝 커널 2D 합성곱 적용
    k_emboss_diag = np.array([[-1.0, -1.0, 0.0], [-1.0, 0.0, 1.0], [0.0, 1.0, 1.0]], dtype=np.float32)
    k_emboss_vert = np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 0.0], [0.0, -1.0, 0.0]], dtype=np.float32)
    k_sharpen = np.array([[0.0, -1.0, 0.0], [-1.0, 5.0, -1.0], [0.0, -1.0, 0.0]], dtype=np.float32)

    emboss_diag = apply_kernel_2d(gray, k_emboss_diag, offset=128.0)
    emboss_vert = apply_kernel_2d(gray, k_emboss_vert, offset=128.0)
    sharpened = apply_kernel_2d(gray, k_sharpen, offset=0.0)

    # [3단계] 중앙값 블러 + 에지 마스크 카툰 필터 파이프라인 적용
    edge_mask, cartoon = apply_cartoon_pipeline(pcb, median_size=5)

    # [4단계] 2D 커널 결과 및 카툰 파이프라인 다중 패널 시각화 저장
    out_path = plot_and_show_panels(
        [
            {"title": "1. Input PCB (RGB)", "image": pcb},
            {"title": "2. Diag Emboss (+128)", "image": emboss_diag, "cmap": "gray"},
            {"title": "3. Vert Emboss (+128)", "image": emboss_vert, "cmap": "gray"},
            {"title": "4. 3x3 Sharpened", "image": sharpened, "cmap": "gray"},
            {"title": "5. Cartoon Edge Mask", "image": edge_mask, "cmap": "gray"},
            {"title": "6. Median Cartoon Output", "image": cartoon},
        ],
        out_name="ch03_step04_convolution_cartoon.png",
        suptitle="ch03 Step 04: 2D Convolution (Emboss/Sharpen) & Cartoon Filter",
    )

    return {
        "step": "step04_convolution_emboss_cartoon",
        "feature": "2D convolution kernels (Emboss +128, Sharpen) & Median-blur Cartoon filter",
        "backend": backend_name(),
        "source_image": "data/raw_8bit/pcb_uneven_light.png",
        "emboss_diag_mean": round(float(emboss_diag.mean()), 2),
        "emboss_diag_std": round(float(emboss_diag.std()), 2),
        "emboss_vert_std": round(float(emboss_vert.std()), 2),
        "sharpen_mean": round(float(sharpened.mean()), 2),
        "sharpen_std": round(float(sharpened.std()), 2),
        "cartoon_edge_keep_ratio": round(float((edge_mask > 0).mean()), 4),
        "cartoon_mean": round(float(cartoon.mean()), 2),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch00 Step 04: 2D Convolution, Emboss & Cartoon", run_step())

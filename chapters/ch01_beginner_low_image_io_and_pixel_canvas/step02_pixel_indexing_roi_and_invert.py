"""ch01 Step 02: (x, y) 좌표 vs [y, x] 행렬 인덱싱, 관심영역(ROI) 통계 및 화소 밝기 반전.

기능 목적:
    1. 컴퓨터 그래픽스·마우스 좌표계의 `(x, y)` 순서와 NumPy/OpenCV 행렬 인덱싱 `[row(y), col(x)]`의
       축 순서를 명확히 구분하고 단일 화소 RGB 값을 조회합니다.
    2. PCB 영상의 중앙 IC 패드 영역(`y: 42~86, x: 42~86`)을 관심영역(ROI)으로 슬라이싱하여
       최솟값·최댓값·평균·표준편차 등 화소 통계를 산출합니다.
    3. `cv2.subtract(255, roi)`(또는 NumPy `255 - roi`)로 밝기 반전(Invert/Negative)을 수행하고
       원본 영상 위에 ROI 경계 및 반전 패치 합성 결과를 시각화합니다.

핵심 원리:
    - 영상 행렬 `img[y, x]`에서 첫 번째 인덱스 `y`는 세로(행, 위→아래), 두 번째 `x`는 가로(열, 왼→오른쪽)입니다.
    - ROI 슬라이싱 `roi = img[y0:y1, x0:x1]`은 메모리를 복사하지 않는 뷰(view)이므로,
      원본 보존이 필요하면 반드시 `.copy()`를 호출해야 합니다.
    - 밝기 반전: `I_inv(y, x) = 255 - I(y, x)` (8-bit 영상 기준).
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np

from shared.cv_backend import backend_name, get_cv2, plot_and_show_panels, show_image
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def invert_pixels(region: np.ndarray) -> np.ndarray:
    """8-bit 영상 영역의 화소 밝기를 255에서 빼서 반전(Negative)합니다."""
    cv2 = get_cv2()
    if cv2 is not None:
        white = np.full_like(region, 255, dtype=np.uint8)
        return cv2.subtract(white, region)
    return (255 - region.astype(np.int16)).clip(0, 255).astype(np.uint8)


def draw_roi_box(rgb: np.ndarray, x0: int, y0: int, x1: int, y1: int) -> np.ndarray:
    """원본 복사본 위에 ROI 영역 테두리를 표시합니다."""
    marked = rgb.copy()
    cv2 = get_cv2()
    if cv2 is not None:
        cv2.rectangle(marked, (x0, y0), (x1 - 1, y1 - 1), (255, 64, 64), 2)
        return marked
    marked[y0 : y0 + 2, x0:x1] = [255, 64, 64]
    marked[y1 - 2 : y1, x0:x1] = [255, 64, 64]
    marked[y0:y1, x0 : x0 + 2] = [255, 64, 64]
    marked[y0:y1, x1 - 2 : x1] = [255, 64, 64]
    return marked


def run_step() -> dict:
    """ch01 Step 02 독립 실습을 실행하고 ROI 통계 및 시각화 경로를 반환합니다."""
    seed_everything(42)

    # [1단계] PCB 영상 로드 및 (x, y) 좌표 vs [y, x] 행렬 인덱싱 확인
    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    sample_x, sample_y = 64, 64  # (x, y) 표기
    pixel_rgb = [int(v) for v in pcb[sample_y, sample_x]]  # 행렬 인덱싱은 반드시 [y, x]

    # [2단계] 관심영역(ROI) 슬라이싱: x=[42, 86), y=[42, 86)
    x0, y0, x1, y1 = 42, 42, 86, 86
    roi = pcb[y0:y1, x0:x1].copy()

    roi_stats = {
        "shape": list(roi.shape),
        "min": int(roi.min()),
        "max": int(roi.max()),
        "mean": round(float(roi.mean()), 2),
        "std": round(float(roi.std()), 2),
    }

    # [3단계] ROI 화소 밝기 반전(255 - roi) 및 원본 위 합성 미리보기
    roi_inverted = invert_pixels(roi)
    pcb_with_box = draw_roi_box(pcb, x0, y0, x1, y1)
    pcb_pasted_inv = pcb.copy()
    pcb_pasted_inv[y0:y1, x0:x1] = roi_inverted

    # [4단계] 4개 패널 시각화 및 창 출력
    out_path = plot_and_show_panels(
        [
            {"title": "Original + ROI Box", "image": pcb_with_box},
            {"title": f"ROI [{y0}:{y1}, {x0}:{x1}]", "image": roi},
            {"title": "ROI Inverted (255 - ROI)", "image": roi_inverted},
            {"title": "Inverted ROI Pasted", "image": pcb_pasted_inv},
        ],
        out_name="ch01_step02_roi_and_invert.png",
        suptitle="ch01 Step 02: [y, x] Indexing, ROI Stats & Pixel Inversion",
    )
    imshow_meta = show_image(
        "ch01 Step 02 - Inverted ROI Composite",
        pcb_pasted_inv,
        out_name="ch01_step02_pasted_invert.png",
    )

    return {
        "step": "step02_pixel_indexing_roi_and_invert",
        "feature": "(x, y) vs [y, x] indexing, ROI slicing statistics, 255 - roi brightness inversion",
        "backend": backend_name(),
        "sample_xy": [sample_x, sample_y],
        "sample_pixel_rgb": pixel_rgb,
        "roi_stats": roi_stats,
        "inverted_roi_mean": round(float(roi_inverted.mean()), 2),
        "mean_sum_check_approx_255": round(float(roi.mean() + roi_inverted.mean()), 2),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
        "imshow_saved_path": imshow_meta["saved_path"],
    }


if __name__ == "__main__":
    print_report("ch01 Step 02: Pixel Indexing, ROI & Invert", run_step())

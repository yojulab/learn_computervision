"""ch01 Step 04: 서로 다른 크기·채널(흑백/컬러) 영상을 리사이즈·스택해 한 화면 멀티 패널로 배치하기.

기능 목적:
    1. 해상도와 채널 수(1채널 그레이스케일 vs 3채널 RGB)가 제각각인 여러 산업·도식 이미지를 로드합니다.
    2. 공통 타일 크기(예: 128×128)로 리사이즈하고 그레이스케일을 3채널로 승격해
       `np.hstack` / `np.vstack`으로 단일 OpenCV 창(`cv2.imshow`)용 2×2 합성 그리드를 만듭니다.
    3. `plot_and_show_panels()`를 통해 영상 패널과 그레이스케일 휘도 히스토그램 패널을
       한 번에 시각화합니다.

핵심 원리:
    - `np.hstack` / `np.vstack`을 적용하려면 결합 방향과 직교하는 축의 크기와 **채널 수(ndim 및 shape[2])**가
      반드시 일치해야 합니다. (흑백 2D `(H, W)` → 3D `(H, W, 3)` 확장: `cv2.cvtColor(..., GRAY2RGB)` 또는 `np.stack([g]*3, -1)`)
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image

from shared.cv_backend import backend_name, get_cv2, plot_and_show_panels, show_image
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def resize_rgb(img: np.ndarray, size_hw: tuple[int, int]) -> np.ndarray:
    """2D/3D 이미지를 지정한 (H, W) 크기의 3채널 RGB uint8로 맞춥니다."""
    th, tw = size_hw
    if img.ndim == 2:
        rgb = np.stack([img, img, img], axis=-1)
    else:
        rgb = img[..., :3]
    cv2 = get_cv2()
    if cv2 is not None:
        return cv2.resize(rgb, (tw, th), interpolation=cv2.INTER_AREA)
    return np.asarray(Image.fromarray(rgb).resize((tw, th), Image.Resampling.BILINEAR), dtype=np.uint8)


def to_grayscale(rgb: np.ndarray) -> np.ndarray:
    """RGB 영상을 단일 채널(2D) 그레이스케일 uint8로 변환합니다."""
    cv2 = get_cv2()
    if cv2 is not None:
        return cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    return np.clip(0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2], 0, 255).astype(np.uint8)


def run_step() -> dict:
    """ch01 Step 04 독립 실습을 실행하고 멀티 패널/스택 시각화 결과를 반환합니다."""
    seed_everything(42)

    # [1단계] 크기와 특성이 서로 다른 4종 영상 로드 및 그레이스케일 생성
    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    defect = load_rgb_image("data/raw_8bit/defect_plate.png")
    edge01 = load_rgb_image("data/images/Edge_detection_betweenPixel_01.png")
    lines = load_rgb_image("data/images/lines.png")
    pcb_gray = to_grayscale(pcb)

    source_shapes = {
        "pcb": list(pcb.shape),
        "pcb_gray_2d": list(pcb_gray.shape),
        "edge01": list(edge01.shape),
        "lines": list(lines.shape),
    }

    # [2단계] 공통 128x128 3채널 RGB로 정규화 후 2x2 단일 캔버스로 스택(hstack -> vstack)
    tile_hw = (128, 128)
    t1 = resize_rgb(pcb, tile_hw)
    t2 = resize_rgb(pcb_gray, tile_hw)  # 2D -> 3채널 자동 확장
    t3 = resize_rgb(edge01, tile_hw)
    t4 = resize_rgb(lines, tile_hw)
    stacked_grid = np.vstack([np.hstack([t1, t2]), np.hstack([t3, t4])])

    # [3단계] 단일 스택 창(cv2.imshow) + 다중 서브플롯(영상 + 히스토그램) 저장·표시
    imshow_meta = show_image(
        "ch01 Step 04 - 2x2 Stacked Grid",
        stacked_grid,
        out_name="ch01_step04_stacked_grid.png",
    )
    out_path = plot_and_show_panels(
        [
            {"title": "PCB Color (128x128)", "image": t1},
            {"title": "PCB Gray (2D->3ch)", "image": t2},
            {"title": "Edge_01 Resized", "image": t3},
            {"title": "Lines Resized", "image": t4},
            {"title": "Defect Plate", "image": resize_rgb(defect, tile_hw)},
            {"title": "PCB Gray Histogram", "hist_gray": pcb_gray},
        ],
        out_name="ch01_step04_multi_panel.png",
        suptitle="ch01 Step 04: Multi-Resolution / Gray+Color Visual Grid",
    )

    return {
        "step": "step04_multi_panel_visual_grid",
        "feature": "Resize heterogeneous images, stack Gray+Color 2x2 grid, and render subplot+histogram",
        "backend": backend_name(),
        "source_shapes": source_shapes,
        "stacked_grid_shape": list(stacked_grid.shape),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
        "imshow_saved_path": imshow_meta["saved_path"],
    }


if __name__ == "__main__":
    print_report("ch01 Step 04: Multi-Panel Visual Grid", run_step())

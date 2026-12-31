"""ch01 Step 01: 영상 읽기(imread), 배열 shape/dtype/바이트 크기 확인 및 BGR vs RGB 채널 반전 시각화.

기능 목적:
    1. 디스크에 저장된 실데이터(`pcb_uneven_light.png`, `Edge_detection_betweenPixel_01.png`)를 불러와
       높이(H)·너비(W)·채널(C) 구조와 `uint8` 자료형, 메모리 바이트 크기(`nbytes`)를 점검합니다.
    2. OpenCV(`cv2.imread`)의 기본 채널 순서인 **BGR**과 Pillow/Matplotlib/일반 RGB 뷰어가 기대하는
       **RGB** 순서가 어긋날 때 색상이 뒤집히는(파랑↔빨강) 현상을 직접 비교 시각화합니다.
    3. `shared/cv_backend.py`의 `plot_and_show_panels()` 및 `show_image()`를 호출해
       `data/outputs/`에 비교 패널을 저장하고 X11 디스플레이 연결 시 즉시 창으로 띄웁니다.

핵심 원리:
    - 디지털 컬러 영상은 `(Height, Width, Channels)` 3차원 `np.ndarray`로 표현됩니다.
    - 메모리 크기(Bytes) = `H × W × C × dtype.itemsize` (`uint8`은 화소당 채널 1바이트).
    - `BGR[..., ::-1]` 슬라이싱(또는 `cv2.cvtColor(..., cv2.COLOR_BGR2RGB)`)으로 채널 순서를 바로잡습니다.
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


def read_image_bgr_and_rgb(rel_path: str) -> tuple[np.ndarray, np.ndarray]:
    """OpenCV가 있으면 cv2.imread(BGR)로 읽고, 없으면 load_rgb_image에서 BGR 뷰를 구성합니다."""
    full_path = _REPO_ROOT / rel_path
    cv2 = get_cv2()
    if cv2 is not None:
        bgr = cv2.imread(str(full_path), cv2.IMREAD_COLOR)
        if bgr is not None:
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            return bgr, rgb
    # 최소 환경(NumPy/Pillow) 폴백: RGB 로드 후 마지막 축을 역순으로 뒤집어 BGR 배열 재현
    rgb = load_rgb_image(rel_path)
    bgr = np.ascontiguousarray(rgb[..., ::-1])
    return bgr, rgb


def inspect_array_metadata(img: np.ndarray, name: str) -> dict[str, object]:
    """영상 배열의 shape(H, W, C), dtype, 총 화소 수, 메모리 바이트 크기를 요약합니다."""
    h, w = img.shape[:2]
    channels = 1 if img.ndim == 2 else int(img.shape[2])
    return {
        "name": name,
        "shape_hwc": list(img.shape),
        "height": int(h),
        "width": int(w),
        "channels": channels,
        "dtype": str(img.dtype),
        "nbytes": int(img.nbytes),
    }


def run_step() -> dict:
    """ch01 Step 01 독립 실습을 실행하고 시각화 결과 경로 및 메타데이터를 반환합니다."""
    seed_everything(42)

    pcb_path = "data/raw_8bit/pcb_uneven_light.png"
    edge_path = "data/images/Edge_detection_betweenPixel_01.png"

    # [1단계] OpenCV BGR / 표준 RGB 순서로 두 영상 로드
    pcb_bgr, pcb_rgb = read_image_bgr_and_rgb(pcb_path)
    edge_bgr, edge_rgb = read_image_bgr_and_rgb(edge_path)

    # [2단계] shape(H, W, C), dtype, 바이트 크기 검사
    pcb_meta = inspect_array_metadata(pcb_rgb, "pcb_uneven_light")
    edge_meta = inspect_array_metadata(edge_rgb, "Edge_detection_betweenPixel_01")

    # BGR 배열을 RGB 뷰어에 그대로 넣었을 때의 채널 반전(R ↔ B) 확인
    rb_mean_diff = float(np.mean(np.abs(pcb_rgb[..., 0].astype(np.int16) - pcb_bgr[..., 0].astype(np.int16))))

    # [3단계] plot_and_show_panels() 및 show_image()로 시각화 저장 및 X11 창 출력
    out_path = plot_and_show_panels(
        [
            {"title": "PCB RGB (Correct)", "image": pcb_rgb},
            {"title": "PCB BGR Swapped (R<->B)", "image": pcb_bgr},
            {"title": "Edge_01 RGB (Correct)", "image": edge_rgb},
            {"title": "Edge_01 BGR Swapped", "image": edge_bgr},
        ],
        out_name="ch01_step01_imread_bgr_rgb.png",
        suptitle="ch01 Step 01: Image Shape & BGR vs RGB Channel Order",
    )
    imshow_meta = show_image(
        "ch01 Step 01 - PCB RGB",
        pcb_rgb,
        out_name="ch01_step01_pcb_rgb.png",
    )

    return {
        "step": "step01_imread_shape_and_bgr_rgb_imshow",
        "feature": "Image imread, shape(H,W,C)/dtype/nbytes inspection, BGR vs RGB channel visualization",
        "backend": backend_name(),
        "pcb_meta": pcb_meta,
        "edge_meta": edge_meta,
        "pcb_red_vs_blue_mean_abs_diff": round(rb_mean_diff, 3),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
        "imshow_saved_path": imshow_meta["saved_path"],
        "displayed_gui": imshow_meta["displayed_gui"],
    }


if __name__ == "__main__":
    print_report("ch01 Step 01: Image I/O & BGR vs RGB", run_step())

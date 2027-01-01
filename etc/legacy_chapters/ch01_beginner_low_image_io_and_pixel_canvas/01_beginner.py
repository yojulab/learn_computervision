"""ch01 Beginner: 영상 읽기/shape/BGR↔RGB/ROI 반전/기본 도형 캔버스 입문 통합 실습."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image, ImageDraw

from shared.cv_backend import backend_name, get_cv2, plot_and_show_panels, show_image
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def run_beginner() -> dict:
    """입문자 초(Beginner-Low) 핵심 I/O·채널·ROI·캔버스 파이프라인을 실행하고 시각화합니다."""
    seed_everything(42)

    # 1. 영상 로드 및 shape / dtype / 메모리 바이트 확인
    pcb_rgb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    pcb_bgr = np.ascontiguousarray(pcb_rgb[..., ::-1])

    # 2. [y, x] 행렬 인덱싱으로 ROI 추출 및 255 - roi 밝기 반전
    roi = pcb_rgb[42:86, 42:86].copy()
    cv2 = get_cv2()
    if cv2 is not None:
        roi_inv = cv2.subtract(np.full_like(roi, 255), roi)
    else:
        roi_inv = (255 - roi.astype(np.int16)).clip(0, 255).astype(np.uint8)

    # 3. 빈 캔버스 위 도형 드로잉
    canvas = np.full((128, 128, 3), 24, dtype=np.uint8)
    if cv2 is not None:
        cv2.rectangle(canvas, (14, 14), (114, 114), (80, 220, 140), 2)
        cv2.circle(canvas, (64, 64), 26, (255, 190, 70), -1)
        cv2.putText(canvas, "CV", (48, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (20, 20, 20), 2)
    else:
        pil_c = Image.fromarray(canvas)
        draw = ImageDraw.Draw(pil_c)
        draw.rectangle([14, 14, 114, 114], outline=(80, 220, 140), width=2)
        draw.ellipse([38, 38, 90, 90], fill=(255, 190, 70))
        draw.text((54, 58), "CV", fill=(20, 20, 20))
        canvas = np.asarray(pil_c, dtype=np.uint8)

    # 4. Active GUI/파일 시각화 (show_image + plot_and_show_panels)
    imshow_meta = show_image("ch01 Beginner - PCB RGB", pcb_rgb, out_name="ch01_beginner_pcb.png")
    out_path = plot_and_show_panels(
        [
            {"title": "PCB RGB", "image": pcb_rgb},
            {"title": "PCB BGR Swapped", "image": pcb_bgr},
            {"title": "ROI Inverted (255-ROI)", "image": roi_inv},
            {"title": "Canvas Shapes", "image": canvas},
        ],
        out_name="ch01_beginner_summary.png",
        suptitle="ch01 Beginner: Image I/O, BGR/RGB, ROI Invert & Canvas",
    )

    return {
        "mode": "beginner",
        "backend": backend_name(),
        "source_image": "data/raw_8bit/pcb_uneven_light.png",
        "image_shape": list(pcb_rgb.shape),
        "dtype": str(pcb_rgb.dtype),
        "nbytes": int(pcb_rgb.nbytes),
        "bgr_channel0_equals_rgb_blue": bool(np.array_equal(pcb_bgr[..., 0], pcb_rgb[..., 2])),
        "roi_mean": round(float(roi.mean()), 2),
        "roi_inverted_mean": round(float(roi_inv.mean()), 2),
        "canvas_shape": list(canvas.shape),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
        "imshow_saved_path": imshow_meta["saved_path"],
    }


if __name__ == "__main__":
    print_report("ch01 Beginner", run_beginner())

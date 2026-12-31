"""ch01 Expert: Pydantic 설정 기반 무결성 검사, ROI 통계, 5종 경계 패딩 및 멀티 패널 시각화."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image, ImageDraw
from pydantic import BaseModel, Field

from shared.cv_backend import backend_name, get_cv2, plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


class ImageIOConfig(BaseModel):
    seed: int = 42
    primary_image: str = "data/raw_8bit/pcb_uneven_light.png"
    secondary_image: str = "data/images/Edge_detection_betweenPixel_01.png"
    roi_box: tuple[int, int, int, int] = (42, 42, 86, 86)  # (x0, y0, x1, y1)
    border_pad: int = Field(default=24, ge=4, le=64)
    tile_size: int = Field(default=128, ge=64, le=256)


def _pad_reflect_101(img: np.ndarray, pad: int) -> np.ndarray:
    cv2 = get_cv2()
    if cv2 is not None:
        return cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_REFLECT_101)
    return np.pad(img, ((pad, pad), (pad, pad), (0, 0)), mode="reflect")


def _pad_replicate(img: np.ndarray, pad: int) -> np.ndarray:
    cv2 = get_cv2()
    if cv2 is not None:
        return cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
    return np.pad(img, ((pad, pad), (pad, pad), (0, 0)), mode="edge")


def _draw_annotated_canvas(rgb: np.ndarray, box: tuple[int, int, int, int]) -> np.ndarray:
    x0, y0, x1, y1 = box
    out = rgb.copy()
    cv2 = get_cv2()
    if cv2 is not None:
        cv2.rectangle(out, (x0, y0), (x1 - 1, y1 - 1), (255, 70, 70), 2)
        cv2.putText(out, "IC_PAD", (x0, max(12, y0 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 230, 80), 1)
        return out
    pil_img = Image.fromarray(out)
    draw = ImageDraw.Draw(pil_img)
    draw.rectangle([x0, y0, x1 - 1, y1 - 1], outline=(255, 70, 70), width=2)
    draw.text((x0, max(2, y0 - 12)), "IC_PAD", fill=(255, 230, 80))
    return np.asarray(pil_img, dtype=np.uint8)


def run_expert(config: ImageIOConfig | None = None) -> dict:
    """Pydantic 검증 설정을 적용해 영상 I/O, ROI 반전, 패딩, 다중 패널 시각화를 실행합니다."""
    cfg = config or ImageIOConfig()
    seed_everything(cfg.seed)

    with measure_latency() as timer:
        pcb = load_rgb_image(cfg.primary_image)
        edge = load_rgb_image(cfg.secondary_image)
        pcb_bgr = np.ascontiguousarray(pcb[..., ::-1])

        x0, y0, x1, y1 = cfg.roi_box
        roi = pcb[y0:y1, x0:x1].copy()
        roi_inv = (255 - roi.astype(np.int16)).clip(0, 255).astype(np.uint8)
        annotated = _draw_annotated_canvas(pcb, cfg.roi_box)

        pad_reflect101 = _pad_reflect_101(roi, cfg.border_pad)
        pad_replicate = _pad_replicate(roi, cfg.border_pad)
        pcb_gray = np.clip(0.299 * pcb[..., 0] + 0.587 * pcb[..., 1] + 0.114 * pcb[..., 2], 0, 255).astype(np.uint8)

        out_path = plot_and_show_panels(
            [
                {"title": "Annotated ROI", "image": annotated},
                {"title": "BGR Swapped", "image": pcb_bgr},
                {"title": "ROI Inverted", "image": roi_inv},
                {"title": "Border REFLECT_101", "image": pad_reflect101},
                {"title": "Border REPLICATE", "image": pad_replicate},
                {"title": "Grayscale Histogram", "hist_gray": pcb_gray},
            ],
            out_name="ch01_expert_io_canvas.png",
            suptitle="ch01 Expert: Pixel I/O, ROI Stats, Borders & Visual Grid",
        )

    rel_out = str(out_path.relative_to(_REPO_ROOT))
    return {
        "mode": "expert",
        "backend": backend_name(),
        "source_images": [cfg.primary_image, cfg.secondary_image],
        "primary_shape": list(pcb.shape),
        "secondary_shape": list(edge.shape),
        "roi_stats": {
            "shape": list(roi.shape),
            "mean": round(float(roi.mean()), 2),
            "std": round(float(roi.std()), 2),
            "inverted_mean": round(float(roi_inv.mean()), 2),
        },
        "padded_shape": list(pad_reflect101.shape),
        "visual_output": rel_out,
        "saved_preview": rel_out,
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch01 Expert", run_expert())

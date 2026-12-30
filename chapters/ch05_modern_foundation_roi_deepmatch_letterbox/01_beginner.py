"""ch05 Beginner: Seed-prompt ROI mask and aspect-preserving Letterbox roundtrip."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image

from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def letterbox_resize(img: np.ndarray, dst_size: int = 128) -> tuple[np.ndarray, float, tuple[int, int]]:
    h, w = img.shape[:2]
    scale = min(dst_size / h, dst_size / w)
    nh, nw = int(round(h * scale)), int(round(w * scale))
    resized = np.asarray(Image.fromarray(img).resize((nw, nh), Image.Resampling.BILINEAR), dtype=np.uint8)
    canvas = np.full((dst_size, dst_size, img.shape[2]), 114, dtype=np.uint8)
    top, left = (dst_size - nh) // 2, (dst_size - nw) // 2
    canvas[top : top + nh, left : left + nw] = resized
    return canvas, scale, (left, top)


def run_beginner() -> dict:
    seed_everything(42)
    plate = load_rgb_image("data/raw_8bit/defect_plate.png")
    gray = plate.mean(axis=2).astype(np.float32) / 255.0

    # Simple positive seed-point mask around center part (64, 64)
    sy, sx = 64, 64
    yy, xx = np.mgrid[0 : gray.shape[0], 0 : gray.shape[1]].astype(np.float32)
    spatial = np.exp(-((yy - sy) ** 2 + (xx - sx) ** 2) / (2.0 * 32.0**2))
    sim = np.exp(-((gray - gray[sy, sx]) ** 2) / (2.0 * 0.14**2))
    prompt_mask = (spatial * sim) >= 0.35

    tilted = load_rgb_image("data/raw_8bit/tilted_nameplate.png")
    lb, scale, (px, py) = letterbox_resize(tilted, dst_size=128)
    box_orig = np.array([24.0, 16.0, 136.0, 112.0], dtype=np.float32)
    box_lb = box_orig * scale + np.array([px, py, px, py], dtype=np.float32)
    box_back = (box_lb - np.array([px, py, px, py], dtype=np.float32)) / scale
    roundtrip_err = float(np.max(np.abs(box_back - box_orig)))

    return {
        "mode": "beginner",
        "prompt_mask_ratio": round(float(prompt_mask.mean()), 4),
        "letterbox_input_hw": list(tilted.shape[:2]),
        "letterbox_output_hw": list(lb.shape[:2]),
        "letterbox_scale": round(float(scale), 4),
        "bbox_roundtrip_err": round(roundtrip_err, 6),
    }


if __name__ == "__main__":
    print_report("ch05 Beginner", run_beginner())

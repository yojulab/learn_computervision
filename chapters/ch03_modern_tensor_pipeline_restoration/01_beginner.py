"""ch03 Beginner: 16-bit scaling, NCHW tensor normalization, and Letterbox resize."""

from __future__ import annotations

import numpy as np
from PIL import Image

from shared.env_config import print_report, seed_everything


def _letterbox_resize(
    img: np.ndarray, dst_size: tuple[int, int] = (64, 64), pad_value: float = 0.0
) -> tuple[np.ndarray, float, tuple[int, int]]:
    h, w = img.shape[:2]
    dh, dw = dst_size
    scale = min(dh / h, dw / w)
    nh, nw = int(round(h * scale)), int(round(w * scale))
    pil = Image.fromarray(np.clip(img * 255.0, 0, 255).astype(np.uint8))
    resized = np.asarray(pil.resize((nw, nh), Image.BILINEAR), dtype=np.float32) / 255.0
    canvas = np.full((dh, dw, 3), pad_value, dtype=np.float32)
    top = (dh - nh) // 2
    left = (dw - nw) // 2
    canvas[top : top + nh, left : left + nw] = resized
    return canvas, scale, (left, top)


def run_beginner() -> dict:
    seed_everything(42)
    rng = np.random.default_rng(42)
    raw16 = rng.integers(500, 62000, size=(2, 48, 72, 3), dtype=np.uint16)
    scaled = raw16.astype(np.float32) / 65535.0
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    nchw = ((scaled - mean) / std).transpose(0, 3, 1, 2)

    lb, scale, (pad_x, pad_y) = _letterbox_resize(scaled[0], dst_size=(64, 64))
    box_orig = np.array([10.0, 8.0, 50.0, 36.0], dtype=np.float32)
    box_lb = box_orig * scale + np.array([pad_x, pad_y, pad_x, pad_y], dtype=np.float32)
    box_inv = (box_lb - np.array([pad_x, pad_y, pad_x, pad_y], dtype=np.float32)) / scale
    roundtrip_err = float(np.max(np.abs(box_inv - box_orig)))

    return {
        "mode": "beginner",
        "nchw_shape": list(nchw.shape),
        "nchw_mean": round(float(nchw.mean()), 4),
        "letterbox_shape": list(lb.shape),
        "letterbox_scale": round(float(scale), 4),
        "bbox_roundtrip_err": round(roundtrip_err, 6),
    }


if __name__ == "__main__":
    print_report("ch03 Beginner", run_beginner())

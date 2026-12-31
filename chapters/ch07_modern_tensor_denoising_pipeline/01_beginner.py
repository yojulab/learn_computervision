"""ch04 Beginner: 16-bit HDR PNG decoding, percentile scaling & NCHW normalization."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np

from shared.dataset_hub import load_hdr_16bit_image, load_rgb_image
from shared.env_config import print_report, seed_everything


def run_beginner() -> dict:
    seed_everything(42)
    hdr16 = load_hdr_16bit_image()
    rgb8 = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")

    # Compare naive full-range scaling (crushed by hot pixels) vs percentile scaling
    naive = hdr16.astype(np.float32) / 65535.0
    lo, hi = np.percentile(hdr16, [1.0, 99.0])
    pct = np.clip((hdr16.astype(np.float32) - lo) / max(hi - lo, 1.0), 0.0, 1.0)

    # Convert 8-bit RGB batch (NHWC) to ImageNet-normalized NCHW tensor
    batch = np.stack([rgb8, rgb8[:, ::-1, :]], axis=0).astype(np.float32) / 255.0
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    nchw = ((batch - mean) / std).transpose(0, 3, 1, 2)

    return {
        "mode": "beginner",
        "hdr16_dtype": str(hdr16.dtype),
        "hdr16_shape": list(hdr16.shape),
        "naive_contrast_std": round(float(naive.std()), 4),
        "percentile_contrast_std": round(float(pct.std()), 4),
        "nchw_shape": list(nchw.shape),
        "nchw_mean": round(float(nchw.mean()), 4),
    }


if __name__ == "__main__":
    print_report("ch04 Beginner", run_beginner())

"""ch01 Beginner: Disk RGB load, BGR/Gray/HSV conversion, spatial filters, HE & Otsu."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import gaussian_filter, median_filter, uniform_filter

from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def rgb_to_gray(rgb: np.ndarray) -> np.ndarray:
    return (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.uint8)


def hist_equalize(gray: np.ndarray) -> np.ndarray:
    hist, _ = np.histogram(gray.ravel(), bins=256, range=(0, 256))
    cdf = hist.cumsum().astype(np.float64)
    cdf = (cdf - cdf.min()) / max(cdf.max() - cdf.min(), 1.0)
    return np.clip(cdf[gray] * 255.0, 0, 255).astype(np.uint8)


def otsu_threshold(gray: np.ndarray) -> int:
    hist, _ = np.histogram(gray.ravel(), bins=256, range=(0, 256))
    total = gray.size
    sum_total = float(np.dot(np.arange(256), hist))
    sum_bg, w_bg, best_var, best_t = 0.0, 0, -1.0, 0
    for t in range(256):
        w_bg += int(hist[t])
        if w_bg == 0 or w_bg == total:
            continue
        w_fg = total - w_bg
        sum_bg += t * float(hist[t])
        m_bg = sum_bg / w_bg
        m_fg = (sum_total - sum_bg) / w_fg
        var_between = w_bg * w_fg * (m_bg - m_fg) ** 2
        if var_between > best_var:
            best_var, best_t = var_between, t
    return best_t


def run_beginner() -> dict:
    seed_everything(42)
    rgb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    bgr = rgb[..., ::-1]
    gray = rgb_to_gray(rgb)

    mean_img = uniform_filter(gray.astype(np.float32), size=3).astype(np.uint8)
    gauss_img = gaussian_filter(gray.astype(np.float32), sigma=1.0).astype(np.uint8)
    med_img = median_filter(gray, size=3)

    eq = hist_equalize(med_img)
    t_otsu = otsu_threshold(eq)
    binary = (eq >= t_otsu).astype(np.uint8)

    return {
        "mode": "beginner",
        "source_image": "data/raw_8bit/pcb_uneven_light.png",
        "rgb_shape": list(rgb.shape),
        "bgr_channel0_matches_rgb_blue": bool(np.array_equal(bgr[..., 0], rgb[..., 2])),
        "gray_mean": round(float(gray.mean()), 3),
        "mean_filter_std": round(float(mean_img.std()), 3),
        "gauss_filter_std": round(float(gauss_img.std()), 3),
        "median_filter_std": round(float(med_img.std()), 3),
        "equalized_std": round(float(eq.std()), 3),
        "otsu_threshold": int(t_otsu),
        "foreground_ratio": round(float(binary.mean()), 4),
    }


if __name__ == "__main__":
    print_report("ch01 Beginner", run_beginner())

"""ch01 Beginner: RGB→Gray/HSV, Gaussian/Median filter, HE, and Otsu thresholding."""

from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter, median_filter

from shared.env_config import print_report, seed_everything


def _make_sample_image(seed: int = 42, size: int = 64) -> np.ndarray:
    rng = np.random.default_rng(seed)
    img = np.full((size, size, 3), 40, dtype=np.float32)
    img[16:48, 16:48] = [190, 210, 120]
    noise = rng.normal(0, 12.0, img.shape).astype(np.float32)
    return np.clip(img + noise, 0, 255).astype(np.uint8)


def _rgb_to_gray(rgb: np.ndarray) -> np.ndarray:
    return (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.uint8)


def _otsu_threshold(gray: np.ndarray) -> int:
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


def _hist_equalize(gray: np.ndarray) -> np.ndarray:
    hist, _ = np.histogram(gray.ravel(), bins=256, range=(0, 256))
    cdf = hist.cumsum().astype(np.float64)
    cdf = (cdf - cdf.min()) / max(cdf.max() - cdf.min(), 1.0)
    return np.clip(cdf[gray] * 255.0, 0, 255).astype(np.uint8)


def run_beginner() -> dict:
    seed_everything(42)
    rgb = _make_sample_image(seed=42)
    gray = _rgb_to_gray(rgb)
    gauss = gaussian_filter(gray.astype(np.float32), sigma=1.0).astype(np.uint8)
    med = median_filter(gray, size=3)
    eq = _hist_equalize(med)
    t_otsu = _otsu_threshold(eq)
    binary = (eq >= t_otsu).astype(np.uint8)

    return {
        "mode": "beginner",
        "image_shape": list(rgb.shape),
        "gray_mean": round(float(gray.mean()), 3),
        "gauss_std": round(float(gauss.std()), 3),
        "equalized_std": round(float(eq.std()), 3),
        "otsu_threshold": int(t_otsu),
        "foreground_ratio": round(float(binary.mean()), 4),
    }


if __name__ == "__main__":
    print_report("ch01 Beginner", run_beginner())

"""ch01 Expert: Color spaces, Bilateral filter, CLAHE, Otsu & Adaptive thresholding."""

from __future__ import annotations

import numpy as np
from pydantic import BaseModel, Field
from scipy.ndimage import gaussian_filter, median_filter, uniform_filter

from shared.env_config import measure_latency, print_report, seed_everything


class PreprocessConfig(BaseModel):
    seed: int = 42
    size: int = Field(default=96, ge=32, le=512)
    bilateral_sigma_spatial: float = Field(default=1.5, gt=0.0)
    bilateral_sigma_range: float = Field(default=25.0, gt=0.0)
    clahe_tiles: int = Field(default=4, ge=2, le=16)
    clahe_clip_limit: float = Field(default=2.0, gt=1.0)
    adaptive_window: int = Field(default=15, ge=3)
    adaptive_c: float = 5.0


def synthesize_uneven_lighting(cfg: PreprocessConfig) -> np.ndarray:
    rng = np.random.default_rng(cfg.seed)
    h = w = cfg.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    gradient = 0.45 + 0.55 * (xx / max(w - 1, 1))
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[..., 0] = 65.0 * gradient
    rgb[..., 1] = 80.0 * gradient
    rgb[..., 2] = 95.0 * gradient
    mask = ((xx - w * 0.5) ** 2 + (yy - h * 0.5) ** 2) <= (w * 0.24) ** 2
    rgb[mask] = np.array([220.0, 170.0, 90.0]) * gradient[mask, None]
    rgb += rng.normal(0.0, 10.0, size=rgb.shape).astype(np.float32)
    # Add sparse salt-and-pepper noise
    sp = rng.random((h, w))
    rgb[sp < 0.01] = 0.0
    rgb[sp > 0.99] = 255.0
    return np.clip(rgb, 0, 255).astype(np.uint8)


def rgb_to_gray_and_hsv(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    f = rgb.astype(np.float32) / 255.0
    gray = (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]) * 255.0
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin

    h = np.zeros_like(cmax)
    nz = delta > 1e-6
    mask_r = nz & (cmax == r)
    mask_g = nz & (cmax == g)
    mask_b = nz & (cmax == b)
    h[mask_r] = (60.0 * ((g[mask_r] - b[mask_r]) / delta[mask_r])) % 360.0
    h[mask_g] = 60.0 * (((b[mask_g] - r[mask_g]) / delta[mask_g]) + 2.0)
    h[mask_b] = 60.0 * (((r[mask_b] - g[mask_b]) / delta[mask_b]) + 4.0)
    s = np.where(cmax > 1e-6, delta / np.maximum(cmax, 1e-6), 0.0)
    v = cmax
    hsv = np.stack([h, s, v], axis=-1)
    return np.clip(gray, 0, 255).astype(np.float32), hsv


def bilateral_filter_2d(
    img: np.ndarray, radius: int = 2, sigma_s: float = 1.5, sigma_r: float = 25.0
) -> np.ndarray:
    """Vectorized bilateral filter using shifted window views."""
    padded = np.pad(img.astype(np.float32), radius, mode="reflect")
    h, w = img.shape
    num = np.zeros((h, w), dtype=np.float32)
    den = np.zeros((h, w), dtype=np.float32)
    inv_s2 = 1.0 / (2.0 * sigma_s**2)
    inv_r2 = 1.0 / (2.0 * sigma_r**2)
    center = img.astype(np.float32)

    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            shifted = padded[radius + dy : radius + dy + h, radius + dx : radius + dx + w]
            w_spatial = np.exp(-(dy * dy + dx * dx) * inv_s2)
            diff = shifted - center
            w_range = np.exp(-(diff * diff) * inv_r2)
            weight = w_spatial * w_range
            num += weight * shifted
            den += weight
    return num / np.maximum(den, 1e-6)


def clahe_enhance(gray: np.ndarray, tiles: int = 4, clip_limit: float = 2.0) -> np.ndarray:
    """Tile-based Contrast Limited Adaptive Histogram Equalization."""
    u8 = np.clip(gray, 0, 255).astype(np.uint8)
    h, w = u8.shape
    out = np.zeros_like(u8)
    th, tw = h // tiles, w // tiles
    for ty in range(tiles):
        for tx in range(tiles):
            y0, y1 = ty * th, (ty + 1) * th if ty < tiles - 1 else h
            x0, x1 = tx * tw, (tx + 1) * tw if tx < tiles - 1 else w
            patch = u8[y0:y1, x0:x1]
            hist, _ = np.histogram(patch.ravel(), bins=256, range=(0, 256))
            limit = max(1.0, clip_limit * patch.size / 256.0)
            excess = np.maximum(hist - limit, 0.0).sum()
            clipped = np.minimum(hist, limit) + (excess / 256.0)
            cdf = np.cumsum(clipped)
            cdf = (cdf - cdf.min()) / max(cdf.max() - cdf.min(), 1e-6)
            out[y0:y1, x0:x1] = np.clip(cdf[patch] * 255.0, 0, 255).astype(np.uint8)
    return out


def otsu_threshold_vec(gray: np.ndarray) -> tuple[int, float]:
    hist, _ = np.histogram(gray.ravel(), bins=256, range=(0, 256))
    prob = hist.astype(np.float64) / max(gray.size, 1)
    omega = np.cumsum(prob)
    mu = np.cumsum(prob * np.arange(256))
    mu_t = mu[-1]
    denom = omega * (1.0 - omega)
    sigma_b2 = np.where(denom > 1e-9, ((mu_t * omega - mu) ** 2) / np.maximum(denom, 1e-9), 0.0)
    best_t = int(np.argmax(sigma_b2))
    return best_t, float(sigma_b2[best_t])


def adaptive_mean_threshold(gray: np.ndarray, window: int = 15, c: float = 5.0) -> np.ndarray:
    local_mean = uniform_filter(gray.astype(np.float32), size=window, mode="reflect")
    return (gray.astype(np.float32) > (local_mean - c)).astype(np.uint8)


def _psnr(ref: np.ndarray, est: np.ndarray) -> float:
    mse = float(np.mean((ref.astype(np.float32) - est.astype(np.float32)) ** 2))
    if mse < 1e-9:
        return 99.0
    return float(20.0 * np.log10(255.0 / np.sqrt(mse)))


def run_expert(config: PreprocessConfig | None = None) -> dict:
    cfg = config or PreprocessConfig()
    seed_everything(cfg.seed)
    with measure_latency() as timer:
        rgb = synthesize_uneven_lighting(cfg)
        gray, hsv = rgb_to_gray_and_hsv(rgb)
        med = median_filter(gray, size=3)
        gauss = gaussian_filter(med, sigma=1.0)
        bilat = bilateral_filter_2d(
            med,
            radius=2,
            sigma_s=cfg.bilateral_sigma_spatial,
            sigma_r=cfg.bilateral_sigma_range,
        )
        clahe = clahe_enhance(bilat, tiles=cfg.clahe_tiles, clip_limit=cfg.clahe_clip_limit)
        otsu_t, otsu_var = otsu_threshold_vec(clahe)
        otsu_mask = (clahe >= otsu_t).astype(np.uint8)
        adapt_mask = adaptive_mean_threshold(
            clahe, window=cfg.adaptive_window, c=cfg.adaptive_c
        )

    return {
        "mode": "expert",
        "image_shape": list(rgb.shape),
        "hsv_sat_mean": round(float(hsv[..., 1].mean()), 4),
        "psnr_gauss_vs_bilat": round(_psnr(gauss, bilat), 3),
        "raw_contrast_std": round(float(gray.std()), 3),
        "clahe_contrast_std": round(float(clahe.std()), 3),
        "otsu_threshold": otsu_t,
        "otsu_between_var": round(otsu_var, 3),
        "otsu_fg_ratio": round(float(otsu_mask.mean()), 4),
        "adaptive_fg_ratio": round(float(adapt_mask.mean()), 4),
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch01 Expert", run_expert())

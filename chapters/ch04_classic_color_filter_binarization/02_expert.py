"""ch01 Expert: RGB/BGR/Gray/HSV/CIE-LAB, 4 spatial filters, CLAHE, Otsu & Adaptive."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from pydantic import BaseModel, Field
from scipy.ndimage import gaussian_filter, median_filter, sobel, uniform_filter

from shared.cv_backend import backend_name, save_comparison_grid
from shared.dataset_hub import load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


class PreprocessConfig(BaseModel):
    seed: int = 42
    image_path: str = "data/raw_8bit/pcb_uneven_light.png"
    bilateral_radius: int = Field(default=2, ge=1, le=5)
    bilateral_sigma_spatial: float = Field(default=1.5, gt=0.0)
    bilateral_sigma_range: float = Field(default=25.0, gt=0.0)
    clahe_tiles: int = Field(default=4, ge=2, le=16)
    clahe_clip_limit: float = Field(default=2.0, gt=1.0)
    adaptive_window: int = Field(default=15, ge=3)
    adaptive_c: float = 5.0


def rgb_to_gray_hsv_lab(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Convert uint8 RGB image to Gray, HSV (H:0..360, S/V:0..1), and CIE L*a*b*."""
    f = rgb.astype(np.float32) / 255.0
    gray = (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]) * 255.0

    # HSV
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin
    h = np.zeros_like(cmax)
    nz = delta > 1e-6
    h[nz & (cmax == r)] = (60.0 * ((g[nz & (cmax == r)] - b[nz & (cmax == r)]) / delta[nz & (cmax == r)])) % 360.0
    h[nz & (cmax == g)] = 60.0 * (((b[nz & (cmax == g)] - r[nz & (cmax == g)]) / delta[nz & (cmax == g)]) + 2.0)
    h[nz & (cmax == b)] = 60.0 * (((r[nz & (cmax == b)] - g[nz & (cmax == b)]) / delta[nz & (cmax == b)]) + 4.0)
    s = np.where(cmax > 1e-6, delta / np.maximum(cmax, 1e-6), 0.0)
    hsv = np.stack([h, s, cmax], axis=-1)

    # sRGB -> linear RGB -> XYZ (D65) -> CIE L*a*b*
    lin = np.where(f <= 0.04045, f / 12.92, ((f + 0.055) / 1.055) ** 2.4)
    x = (0.4124564 * lin[..., 0] + 0.3575761 * lin[..., 1] + 0.1804375 * lin[..., 2]) / 0.95047
    y = (0.2126729 * lin[..., 0] + 0.7151522 * lin[..., 1] + 0.0721750 * lin[..., 2]) / 1.00000
    z = (0.0193339 * lin[..., 0] + 0.1191920 * lin[..., 1] + 0.9503041 * lin[..., 2]) / 1.08883

    eps = 216.0 / 24389.0
    kappa = 24389.0 / 27.0

    def _f(t: np.ndarray) -> np.ndarray:
        return np.where(t > eps, np.cbrt(t), (kappa * t + 16.0) / 116.0)

    fx, fy, fz = _f(x), _f(y), _f(z)
    l_star = 116.0 * fy - 16.0
    a_star = 500.0 * (fx - fy)
    b_star = 200.0 * (fy - fz)
    lab = np.stack([l_star, a_star, b_star], axis=-1)
    return np.clip(gray, 0, 255).astype(np.float32), hsv, lab


def bilateral_filter_2d(
    img: np.ndarray, radius: int = 2, sigma_s: float = 1.5, sigma_r: float = 25.0
) -> np.ndarray:
    """Vectorized bilateral filter preserving sharp edges while smoothing noise."""
    center = img.astype(np.float32)
    padded = np.pad(center, radius, mode="reflect")
    h, w = center.shape
    num = np.zeros((h, w), dtype=np.float32)
    den = np.zeros((h, w), dtype=np.float32)
    inv_s2 = 1.0 / (2.0 * sigma_s**2)
    inv_r2 = 1.0 / (2.0 * sigma_r**2)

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
    return 99.0 if mse < 1e-9 else float(20.0 * np.log10(255.0 / np.sqrt(mse)))


def _edge_energy(img: np.ndarray) -> float:
    gx = sobel(img.astype(np.float32), axis=1)
    gy = sobel(img.astype(np.float32), axis=0)
    return float(np.mean(np.hypot(gx, gy)))


def _iou(a: np.ndarray, b: np.ndarray) -> float:
    inter = float(np.sum((a > 0) & (b > 0)))
    union = float(np.sum((a > 0) | (b > 0)))
    return inter / max(union, 1.0)


def run_expert(config: PreprocessConfig | None = None) -> dict:
    cfg = config or PreprocessConfig()
    seed_everything(cfg.seed)
    with measure_latency() as timer:
        rgb = load_rgb_image(cfg.image_path)
        gray, hsv, lab = rgb_to_gray_hsv_lab(rgb)
        # HSV copper/gold solder pad color mask
        solder_mask = (hsv[..., 0] >= 25.0) & (hsv[..., 0] <= 75.0) & (hsv[..., 1] >= 0.35)

        mean_f = uniform_filter(gray, size=3)
        med_f = median_filter(gray, size=3)
        gauss_f = gaussian_filter(med_f, sigma=1.0)
        bilat_f = bilateral_filter_2d(
            med_f,
            radius=cfg.bilateral_radius,
            sigma_s=cfg.bilateral_sigma_spatial,
            sigma_r=cfg.bilateral_sigma_range,
        )

        # Compare HE vs CLAHE
        hist, _ = np.histogram(bilat_f.ravel(), bins=256, range=(0, 256))
        cdf = hist.cumsum().astype(np.float64)
        cdf = (cdf - cdf.min()) / max(cdf.max() - cdf.min(), 1e-6)
        he_img = np.clip(cdf[np.clip(bilat_f, 0, 255).astype(np.uint8)] * 255.0, 0, 255).astype(np.uint8)
        clahe_img = clahe_enhance(bilat_f, tiles=cfg.clahe_tiles, clip_limit=cfg.clahe_clip_limit)

        otsu_t, otsu_var = otsu_threshold_vec(clahe_img)
        otsu_mask = (clahe_img >= otsu_t).astype(np.uint8)
        adapt_mask = adaptive_mean_threshold(clahe_img, window=cfg.adaptive_window, c=cfg.adaptive_c)

        out_path = save_comparison_grid(
            [rgb, lab[..., 0] * 2.55, bilat_f, clahe_img, otsu_mask, adapt_mask],
            ["Input RGB", "CIE L*", "Bilateral", "CLAHE", f"Otsu(t={otsu_t})", "Adaptive"],
            "ch01_classic_preprocess.png",
        )

    return {
        "mode": "expert",
        "backend": backend_name(),
        "source_image": cfg.image_path,
        "image_shape": list(rgb.shape),
        "hsv_sat_mean": round(float(hsv[..., 1].mean()), 4),
        "lab_l_range": [round(float(lab[..., 0].min()), 2), round(float(lab[..., 0].max()), 2)],
        "hsv_solder_mask_ratio": round(float(solder_mask.mean()), 4),
        "filter_psnr_vs_median": {
            "mean": round(_psnr(med_f, mean_f), 3),
            "gaussian": round(_psnr(med_f, gauss_f), 3),
            "bilateral": round(_psnr(med_f, bilat_f), 3),
        },
        "edge_preservation": {
            "gaussian": round(_edge_energy(gauss_f), 3),
            "bilateral": round(_edge_energy(bilat_f), 3),
        },
        "he_contrast_std": round(float(he_img.std()), 3),
        "clahe_contrast_std": round(float(clahe_img.std()), 3),
        "otsu_threshold": otsu_t,
        "otsu_between_var": round(otsu_var, 3),
        "otsu_vs_adaptive_iou": round(_iou(otsu_mask, adapt_mask), 4),
        "saved_preview": str(out_path.relative_to(_REPO_ROOT)),
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch01 Expert", run_expert())

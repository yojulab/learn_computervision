"""ch03 Expert: 16-bit NCHW pipeline, denoising (PSNR/SSIM), SAM-style prompt ROI, Letterbox."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from PIL import Image
from pydantic import BaseModel, Field
from scipy.ndimage import gaussian_filter, uniform_filter

from shared.env_config import measure_latency, print_report, seed_everything


class RestorationConfig(BaseModel):
    seed: int = 42
    batch_size: int = Field(default=4, ge=1, le=32)
    height: int = Field(default=64, ge=32, le=256)
    width: int = Field(default=96, ge=32, le=256)
    target_size: int = Field(default=80, ge=32, le=256)
    noise_sigma: float = Field(default=0.08, ge=0.0, le=0.5)
    prompt_point: tuple[int, int] = (32, 48)


@dataclass
class LetterboxTransform:
    scale: float
    pad_left: int
    pad_top: int
    orig_hw: tuple[int, int]

    def forward_box(self, box: np.ndarray) -> np.ndarray:
        offset = np.array([self.pad_left, self.pad_top, self.pad_left, self.pad_top], dtype=np.float32)
        return box.astype(np.float32) * self.scale + offset

    def inverse_box(self, box: np.ndarray) -> np.ndarray:
        offset = np.array([self.pad_left, self.pad_top, self.pad_left, self.pad_top], dtype=np.float32)
        inv = (box.astype(np.float32) - offset) / max(self.scale, 1e-8)
        h, w = self.orig_hw
        inv[[0, 2]] = np.clip(inv[[0, 2]], 0.0, float(w))
        inv[[1, 3]] = np.clip(inv[[1, 3]], 0.0, float(h))
        return inv


def percentile_scale_16bit(batch_u16: np.ndarray, low_p: float = 1.0, high_p: float = 99.0) -> np.ndarray:
    f = batch_u16.astype(np.float32)
    lo = np.percentile(f, low_p, axis=(1, 2), keepdims=True)
    hi = np.percentile(f, high_p, axis=(1, 2), keepdims=True)
    return np.clip((f - lo) / np.maximum(hi - lo, 1.0), 0.0, 1.0)


def compute_psnr(clean: np.ndarray, est: np.ndarray) -> float:
    mse = float(np.mean((clean - est) ** 2))
    if mse < 1e-10:
        return 99.0
    return float(10.0 * np.log10(1.0 / mse))


def compute_ssim(clean: np.ndarray, est: np.ndarray) -> float:
    """Global-window SSIM approximation over 2D/3D normalized [0,1] arrays."""
    c1, c2 = 0.01**2, 0.03**2
    mu_x = uniform_filter(clean, size=5)
    mu_y = uniform_filter(est, size=5)
    sig_x = np.maximum(uniform_filter(clean * clean, size=5) - mu_x * mu_x, 0.0)
    sig_y = np.maximum(uniform_filter(est * est, size=5) - mu_y * mu_y, 0.0)
    sig_xy = uniform_filter(clean * est, size=5) - mu_x * mu_y
    num = (2.0 * mu_x * mu_y + c1) * (2.0 * sig_xy + c2)
    den = (mu_x * mu_x + mu_y * mu_y + c1) * (sig_x + sig_y + c2)
    return float(np.mean(num / np.maximum(den, 1e-8)))


def haar_soft_denoise_2d(img: np.ndarray, thresh: float = 0.05) -> np.ndarray:
    """Single-level 2D Haar wavelet soft-thresholding denoising."""
    h, w = img.shape
    h2, w2 = (h // 2) * 2, (w // 2) * 2
    x = img[:h2, :w2]
    a, b = x[0::2, 0::2], x[0::2, 1::2]
    c, d = x[1::2, 0::2], x[1::2, 1::2]
    ll = 0.5 * (a + b + c + d)
    lh = 0.5 * (a - b + c - d)
    hl = 0.5 * (a + b - c - d)
    hh = 0.5 * (a - b - c + d)

    def _shrink(arr: np.ndarray) -> np.ndarray:
        return np.sign(arr) * np.maximum(np.abs(arr) - thresh, 0.0)

    lh_s, hl_s, hh_s = _shrink(lh), _shrink(hl), _shrink(hh)
    out = img.copy()
    out[0:h2:2, 0:w2:2] = 0.5 * (ll + lh_s + hl_s + hh_s)
    out[0:h2:2, 1:w2:2] = 0.5 * (ll - lh_s + hl_s - hh_s)
    out[1:h2:2, 0:w2:2] = 0.5 * (ll + lh_s - hl_s - hh_s)
    out[1:h2:2, 1:w2:2] = 0.5 * (ll - lh_s - hl_s + hh_s)
    return np.clip(out, 0.0, 1.0)


def sam_style_seed_mask(gray: np.ndarray, seed_yx: tuple[int, int]) -> tuple[np.ndarray, np.ndarray]:
    """Compare SAM-style Gaussian spatial+intensity attention mask vs classic Otsu-like threshold."""
    h, w = gray.shape
    sy, sx = np.clip(seed_yx[0], 0, h - 1), np.clip(seed_yx[1], 0, w - 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist2 = (yy - sy) ** 2 + (xx - sx) ** 2
    spatial_prior = np.exp(-dist2 / (2.0 * (min(h, w) * 0.25) ** 2))
    feat_sim = np.exp(-((gray - gray[sy, sx]) ** 2) / (2.0 * 0.12**2))
    attn = spatial_prior * feat_sim
    sam_mask = attn >= 0.35
    classic_mask = gray >= float(np.mean(gray) + 0.3 * np.std(gray))
    return sam_mask, classic_mask


def letterbox_image(img: np.ndarray, target_size: int) -> tuple[np.ndarray, LetterboxTransform]:
    h, w = img.shape[:2]
    scale = min(target_size / h, target_size / w)
    nh, nw = int(round(h * scale)), int(round(w * scale))
    pil = Image.fromarray(np.clip(img * 255.0, 0, 255).astype(np.uint8))
    resized = np.asarray(pil.resize((nw, nh), Image.BILINEAR), dtype=np.float32) / 255.0
    canvas = np.full((target_size, target_size, img.shape[2]), 0.447, dtype=np.float32)
    top = (target_size - nh) // 2
    left = (target_size - nw) // 2
    canvas[top : top + nh, left : left + nw] = resized
    return canvas, LetterboxTransform(scale=scale, pad_left=left, pad_top=top, orig_hw=(h, w))


def run_expert(config: RestorationConfig | None = None) -> dict:
    cfg = config or RestorationConfig()
    seed_everything(cfg.seed)
    rng = np.random.default_rng(cfg.seed)
    with measure_latency() as timer:
        clean = np.full((cfg.batch_size, cfg.height, cfg.width, 3), 0.2, dtype=np.float32)
        yy, xx = np.mgrid[0 : cfg.height, 0 : cfg.width]
        obj = ((yy - cfg.height * 0.5) ** 2 + (xx - cfg.width * 0.5) ** 2) <= (cfg.height * 0.25) ** 2
        clean[:, obj] = [0.85, 0.72, 0.35]

        noisy = np.clip(clean + rng.normal(0.0, cfg.noise_sigma, clean.shape).astype(np.float32), 0.0, 1.0)
        raw_u16 = (noisy * 65535.0).astype(np.uint16)
        norm_batch = percentile_scale_16bit(raw_u16)
        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
        nchw = ((norm_batch - mean) / std).transpose(0, 3, 1, 2)

        clean_g = clean[0].mean(axis=2)
        noisy_g = noisy[0].mean(axis=2)
        den_haar = haar_soft_denoise_2d(noisy_g, thresh=0.06)
        den_gauss = gaussian_filter(noisy_g, sigma=0.8)

        sam_mask, classic_mask = sam_style_seed_mask(den_gauss, cfg.prompt_point)
        iou_sam = float(np.sum(sam_mask & obj) / max(np.sum(sam_mask | obj), 1))
        iou_classic = float(np.sum(classic_mask & obj) / max(np.sum(classic_mask | obj), 1))

        lb_img, tf = letterbox_image(clean[0], cfg.target_size)
        box = np.array([20.0, 14.0, 74.0, 50.0], dtype=np.float32)
        box_rt = tf.inverse_box(tf.forward_box(box))
        box_err = float(np.max(np.abs(box_rt - box)))

    return {
        "mode": "expert",
        "nchw_shape": list(nchw.shape),
        "noisy_psnr": round(compute_psnr(clean_g, noisy_g), 3),
        "haar_psnr": round(compute_psnr(clean_g, den_haar), 3),
        "haar_ssim": round(compute_ssim(clean_g, den_haar), 4),
        "sam_roi_iou": round(iou_sam, 4),
        "classic_roi_iou": round(iou_classic, 4),
        "letterbox_shape": list(lb_img.shape),
        "bbox_roundtrip_err": round(box_err, 6),
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch03 Expert", run_expert())

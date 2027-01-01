"""ch04 Expert: HDR 16-bit tone mapping, TensorCompose pipeline, Haar & NLM denoising."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from pydantic import BaseModel, Field
from scipy.ndimage import uniform_filter

from shared.cv_backend import backend_name, save_comparison_grid
from shared.dataset_hub import load_hdr_16bit_image, load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


class TensorPipelineConfig(BaseModel):
    seed: int = 42
    batch_size: int = Field(default=8, ge=1, le=64)
    gamma: float = Field(default=0.75, gt=0.1, lt=3.0)
    haar_thresh: float = Field(default=0.05, gt=0.0, lt=0.5)
    nlm_h: float = Field(default=0.09, gt=0.0, lt=0.5)


class TensorCompose:
    """Functional torchvision.transforms.v2-style batched tensor pipeline."""

    def __init__(self, ops: list[Callable[[np.ndarray], np.ndarray]]) -> None:
        self.ops = ops

    def __call__(self, batch: np.ndarray) -> np.ndarray:
        out = batch
        for op in self.ops:
            out = op(out)
        return out


def percentile_and_log_tonemap(hdr16: np.ndarray, gamma: float = 0.75) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    naive = hdr16.astype(np.float32) / 65535.0
    lo, hi = np.percentile(hdr16, [1.0, 99.0])
    pct = np.clip((hdr16.astype(np.float32) - lo) / max(hi - lo, 1.0), 0.0, 1.0)
    log_norm = np.log1p(pct * 9.0) / np.log1p(9.0)
    toned = np.power(np.clip(log_norm, 0.0, 1.0), gamma)
    return naive, pct, toned


def compute_psnr(clean: np.ndarray, est: np.ndarray) -> float:
    mse = float(np.mean((clean - est) ** 2))
    return 99.0 if mse < 1e-10 else float(10.0 * np.log10(1.0 / mse))


def compute_ssim(clean: np.ndarray, est: np.ndarray) -> float:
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
    h, w = img.shape
    h2, w2 = (h // 2) * 2, (w // 2) * 2
    x = img[:h2, :w2]
    a, b, c, d = x[0::2, 0::2], x[0::2, 1::2], x[1::2, 0::2], x[1::2, 1::2]
    ll = 0.5 * (a + b + c + d)
    lh = 0.5 * (a - b + c - d)
    hl = 0.5 * (a + b - c - d)
    hh = 0.5 * (a - b - c + d)
    shrink = lambda arr: np.sign(arr) * np.maximum(np.abs(arr) - thresh, 0.0)
    lhs, hls, hhs = shrink(lh), shrink(hl), shrink(hh)
    out = img.copy()
    out[0:h2:2, 0:w2:2] = 0.5 * (ll + lhs + hls + hhs)
    out[0:h2:2, 1:w2:2] = 0.5 * (ll - lhs + hls - hhs)
    out[1:h2:2, 0:w2:2] = 0.5 * (ll + lhs - hls - hhs)
    out[1:h2:2, 1:w2:2] = 0.5 * (ll - lhs - hls + hhs)
    return np.clip(out, 0.0, 1.0)


def nlm_patch_denoise(img: np.ndarray, search_r: int = 2, h_param: float = 0.09) -> np.ndarray:
    """Lightweight vectorized Non-Local Means denoising using patch MSE weights."""
    padded = np.pad(img, search_r, mode="reflect")
    h, w = img.shape
    acc = np.zeros((h, w), dtype=np.float32)
    wsum = np.zeros((h, w), dtype=np.float32)
    inv_h2 = 1.0 / max(h_param * h_param, 1e-6)
    for dy in range(-search_r, search_r + 1):
        for dx in range(-search_r, search_r + 1):
            shifted = padded[search_r + dy : search_r + dy + h, search_r + dx : search_r + dx + w]
            patch_dist = uniform_filter((img - shifted) ** 2, size=3, mode="reflect")
            weight = np.exp(-patch_dist * inv_h2)
            acc += weight * shifted
            wsum += weight
    return np.clip(acc / np.maximum(wsum, 1e-6), 0.0, 1.0)


def run_expert(config: TensorPipelineConfig | None = None) -> dict:
    cfg = config or TensorPipelineConfig()
    seed_everything(cfg.seed)
    rng = np.random.default_rng(cfg.seed)
    with measure_latency() as timer:
        hdr16 = load_hdr_16bit_image()
        naive, pct, toned = percentile_and_log_tonemap(hdr16, gamma=cfg.gamma)

        # Compare dynamic range preservation (unique intensity bins in 8-bit projection)
        bins_naive = int(len(np.unique(np.clip(naive * 255.0, 0, 255).astype(np.uint8))))
        bins_pct = int(len(np.unique(np.clip(toned * 255.0, 0, 255).astype(np.uint8))))

        # Batched TensorCompose vs per-sample loop
        rgb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
        batch_nhwc = np.stack([rgb for _ in range(cfg.batch_size)], axis=0)
        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(1, 3, 1, 1)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(1, 3, 1, 1)
        compose = TensorCompose(
            [
                lambda x: x.astype(np.float32) / 255.0,
                lambda x: x.transpose(0, 3, 1, 2),
                lambda x: (x - mean) / std,
            ]
        )
        with measure_latency() as t_batch:
            nchw_batch = compose(batch_nhwc)
        with measure_latency() as t_loop:
            _ = np.stack(
                [((img.astype(np.float32) / 255.0).transpose(2, 0, 1) - mean[0]) / std[0] for img in batch_nhwc],
                axis=0,
            )

        # Denoising comparison on HDR structure
        noisy = np.clip(toned + rng.normal(0.0, 0.06, toned.shape).astype(np.float32), 0.0, 1.0)
        den_haar = haar_soft_denoise_2d(noisy, thresh=cfg.haar_thresh)
        den_nlm = nlm_patch_denoise(noisy, search_r=2, h_param=cfg.nlm_h)

        out_path = save_comparison_grid(
            [naive, pct, toned, noisy, den_haar, den_nlm],
            ["HDR Naive", "HDR Pct 1-99", "Log+Gamma", "Noisy", "Haar Denoise", "NLM Denoise"],
            "ch04_hdr16_denoising.png",
        )

    return {
        "mode": "expert",
        "backend": backend_name(),
        "hdr16_dtype": str(hdr16.dtype),
        "dynamic_bins_naive_vs_toned": [bins_naive, bins_pct],
        "nchw_batch_shape": list(nchw_batch.shape),
        "pipeline_latency_ms": {"batched": round(t_batch.elapsed_ms, 3), "loop": round(t_loop.elapsed_ms, 3)},
        "noisy_psnr": round(compute_psnr(toned, noisy), 3),
        "haar_psnr": round(compute_psnr(toned, den_haar), 3),
        "haar_ssim": round(compute_ssim(toned, den_haar), 4),
        "nlm_psnr": round(compute_psnr(toned, den_nlm), 3),
        "nlm_ssim": round(compute_ssim(toned, den_nlm), 4),
        "saved_preview": str(out_path.relative_to(_REPO_ROOT)),
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch04 Expert", run_expert())

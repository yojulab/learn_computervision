"""ch00 Expert: Nyquist 표본화·에일리어싱, 동시대비/마하밴드 프로파일, 엠보싱·카툰 합성곱 뱅크."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from pydantic import BaseModel, Field
from scipy.ndimage import convolve, gaussian_filter, median_filter, sobel

from shared.cv_backend import backend_name, get_cv2, save_comparison_grid
from shared.dataset_hub import load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


class FoundationConfig(BaseModel):
    seed: int = 42
    downsample_stride: int = Field(default=4, ge=2, le=8)
    antialias_sigma: float = Field(default=1.4, gt=0.0)
    quant_bits_low: int = Field(default=2, ge=1, le=7)
    cartoon_median_size: int = Field(default=5, ge=3)


def _apply_kernel_2d(gray: np.ndarray, kernel: np.ndarray, offset: float = 0.0) -> np.ndarray:
    cv2 = get_cv2()
    if cv2 is not None:
        out = cv2.filter2D(gray.astype(np.float32), -1, kernel.astype(np.float32)) + offset
    else:
        out = convolve(gray.astype(np.float32), kernel.astype(np.float32), mode="nearest") + offset
    return np.clip(out, 0, 255).astype(np.uint8)


def _cartoon_edge_preserving(rgb: np.ndarray, median_size: int = 5) -> tuple[np.ndarray, np.ndarray]:
    """기존 codes/blurrings_median.py 흐름 재현: 중앙값 블러 + 에지 마스크 합성."""
    cv2 = get_cv2()
    if cv2 is not None:
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        blurred = cv2.medianBlur(gray, median_size)
        edges = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, blockSize=9, C=6
        )
        smooth_rgb = cv2.edgePreservingFilter(rgb, flags=1, sigma_s=45, sigma_r=0.4)
        cartoon = cv2.bitwise_and(smooth_rgb, smooth_rgb, mask=edges)
        return edges, cartoon

    gray = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.float32)
    blurred = median_filter(gray, size=median_size)
    mag = np.hypot(sobel(blurred, axis=1), sobel(blurred, axis=0))
    edge_mask = (mag < 42.0).astype(np.uint8) * 255
    smooth_rgb = np.stack([median_filter(rgb[..., c], size=median_size) for c in range(3)], axis=-1)
    cartoon = np.where(edge_mask[..., None] > 0, smooth_rgb, 0).astype(np.uint8)
    return edge_mask, cartoon


def _nyquist_aliasing_demo(stride: int, sigma: float) -> dict[str, object]:
    """고주파 줄무늬 패턴에서 나이퀴스트 미충족(에일리어싱) vs 가우시안 안티에일리어싱 비교."""
    h, w = 128, 128
    xx = np.arange(w, dtype=np.float32)
    high_freq = 127.5 + 127.5 * np.sin(2.0 * np.pi * xx / 5.0)
    stripe = np.broadcast_to(high_freq[None, :], (h, w)).astype(np.float32)

    naive_sub = stripe[::stride, ::stride]
    aa_smooth = gaussian_filter(stripe, sigma=sigma)
    aa_sub = aa_smooth[::stride, ::stride]

    # 고주파 잔여 에너지(에일리어싱 지표): 수평 1차 차분 표준편차 비교
    naive_alias_std = float(np.std(np.diff(naive_sub, axis=1)))
    aa_alias_std = float(np.std(np.diff(aa_sub, axis=1)))
    return {
        "stripe": stripe.astype(np.uint8),
        "naive_sub": naive_sub.astype(np.uint8),
        "aa_sub": aa_sub.astype(np.uint8),
        "naive_alias_std": naive_alias_std,
        "aa_alias_std": aa_alias_std,
    }


def _simultaneous_contrast_illusion() -> tuple[np.ndarray, float]:
    """동시대비(Simultaneous Contrast) 패턴: 중앙 패치 밝기는 동일(128)하지만 배경에 따라 다르게 인지."""
    h, w = 96, 192
    img = np.zeros((h, w), dtype=np.uint8)
    img[:, : w // 2] = 32
    img[:, w // 2 :] = 224
    img[32:64, 32:64] = 128
    img[32:64, 128:160] = 128
    contrast_delta = float(img[32:64, 128:160].mean() - img[32:64, 32:64].mean())
    return img, contrast_delta


def run_expert(config: FoundationConfig | None = None) -> dict:
    cfg = config or FoundationConfig()
    seed_everything(cfg.seed)
    with measure_latency() as timer:
        edge_01 = load_rgb_image("data/images/Edge_detection_betweenPixel_01.png")
        edge_02 = load_rgb_image("data/images/Edge_detection_betweenPixel_02.png")
        pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
        gray = (0.299 * pcb[..., 0] + 0.587 * pcb[..., 1] + 0.114 * pcb[..., 2]).astype(np.float32)

        # Nyquist aliasing experiment
        nyq = _nyquist_aliasing_demo(cfg.downsample_stride, cfg.antialias_sigma)

        # Simultaneous contrast illusion check
        illusion, patch_diff = _simultaneous_contrast_illusion()

        # Legacy embossings.py kernels + sharpen kernel
        k_emboss_1 = np.array([[-1, -1, 0], [-1, 0, 1], [0, 1, 1]], dtype=np.float32)
        k_emboss_2 = np.array([[0, 1, 0], [0, 0, 0], [0, -1, 0]], dtype=np.float32)
        k_sharpen = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
        emboss_1 = _apply_kernel_2d(gray, k_emboss_1, offset=128.0)
        emboss_2 = _apply_kernel_2d(gray, k_emboss_2, offset=128.0)
        sharpened = _apply_kernel_2d(gray, k_sharpen, offset=0.0)

        # Legacy blurrings_median.py cartoon edge-preserving pipeline
        edge_mask, cartoon = _cartoon_edge_preserving(pcb, median_size=cfg.cartoon_median_size)

        # Quantization comparison
        levels = 2**cfg.quant_bits_low
        step = 256.0 / levels
        q_low = np.clip(np.floor(gray / step) * step + step * 0.5, 0, 255).astype(np.uint8)

        out_path = save_comparison_grid(
            [edge_01, illusion, nyq["naive_sub"], nyq["aa_sub"], emboss_1, cartoon],
            ["BetweenPixel 01", "Simultaneous Contrast", "Naive Alias", "Anti-Aliased", "Emboss +128", "Cartoon Edge"],
            "ch00_foundation_kernels_grid.png",
        )

    return {
        "mode": "expert",
        "backend": backend_name(),
        "source_images": [
            "data/images/Edge_detection_betweenPixel_01.png",
            "data/images/Edge_detection_betweenPixel_02.png",
            "data/raw_8bit/pcb_uneven_light.png",
        ],
        "edge_02_shape": list(edge_02.shape),
        "simultaneous_contrast_patch_diff": round(patch_diff, 4),
        "naive_alias_std": round(float(nyq["naive_alias_std"]), 3),
        "antialias_std": round(float(nyq["aa_alias_std"]), 3),
        "kernel_stats": {
            "emboss_1_std": round(float(emboss_1.std()), 2),
            "emboss_2_std": round(float(emboss_2.std()), 2),
            "sharpen_std": round(float(sharpened.std()), 2),
            "quantized_unique_levels": int(len(np.unique(q_low))),
        },
        "cartoon_edge_keep_ratio": round(float((edge_mask > 0).mean()), 4),
        "saved_preview": str(out_path.relative_to(_REPO_ROOT)),
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch00 Expert", run_expert())

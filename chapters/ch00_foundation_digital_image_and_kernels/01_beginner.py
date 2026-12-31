"""ch00 Beginner: 디지털 영상 기본 원리(휘도=조도x반사율, 표본화/양자화)와 엠보싱 합성곱."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import convolve

from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def quantize_uint8(gray: np.ndarray, bits: int) -> np.ndarray:
    """8-bit 영상의 비트 심도를 bits(1~8)로 줄여 양자화 손실을 관찰합니다."""
    levels = 2**bits
    step = 256.0 / levels
    return np.clip(np.floor(gray / step) * step + step * 0.5, 0, 255).astype(np.uint8)


def psnr_db(ref: np.ndarray, target: np.ndarray) -> float:
    mse = float(np.mean((ref.astype(np.float32) - target.astype(np.float32)) ** 2))
    return 99.0 if mse < 1e-8 else float(20.0 * np.log10(255.0 / np.sqrt(mse)))


def run_beginner() -> dict:
    seed_everything(42)

    # 1. 이전 저장소 data/images/Edge_detection_betweenPixel_01.png (픽셀 간 에지 경계 도식)
    edge_fig = load_rgb_image("data/images/Edge_detection_betweenPixel_01.png")
    edge_gray = edge_fig.mean(axis=2).astype(np.float32)
    grad_x = np.abs(np.diff(edge_gray, axis=1))
    strong_edge_steps = int((grad_x > 25.0).sum())

    # 2. 삼원 자극 RGB -> 휘도(Y) 및 휘도 = 조도(L) x 반사율(R) 물리 모델
    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    lum = (0.299 * pcb[..., 0] + 0.587 * pcb[..., 1] + 0.114 * pcb[..., 2]).astype(np.float32)
    h, w = lum.shape
    xx = np.linspace(0.35, 1.0, w, dtype=np.float32)[None, :]
    illum = np.broadcast_to(xx, (h, w))
    reflectance = lum / np.maximum(illum, 1e-4)
    reconstructed = np.clip(illum * reflectance, 0.0, 255.0)

    # 3. 양자화(8-bit -> 4-bit / 2-bit) 계조 손실(PSNR)
    q4 = quantize_uint8(lum, bits=4)
    q2 = quantize_uint8(lum, bits=2)

    # 4. 기존 codes/embossings.py 핵심 재현: 3x3 엠보싱 2D 합성곱 + 128 오프셋
    emboss_kernel = np.array(
        [
            [-1.0, -1.0, 0.0],
            [-1.0, 0.0, 1.0],
            [0.0, 1.0, 1.0],
        ],
        dtype=np.float32,
    )
    embossed = np.clip(convolve(lum, emboss_kernel, mode="nearest") + 128.0, 0, 255).astype(np.uint8)

    return {
        "mode": "beginner",
        "source_images": [
            "data/images/Edge_detection_betweenPixel_01.png",
            "data/raw_8bit/pcb_uneven_light.png",
        ],
        "edge_fig_shape": list(edge_fig.shape),
        "strong_pixel_boundary_steps": strong_edge_steps,
        "illumination_reflectance_max_err": round(float(np.max(np.abs(lum - reconstructed))), 4),
        "quantize_4bit_psnr_db": round(psnr_db(lum, q4), 2),
        "quantize_2bit_psnr_db": round(psnr_db(lum, q2), 2),
        "emboss_mean": round(float(embossed.mean()), 2),
        "emboss_std": round(float(embossed.std()), 2),
    }


if __name__ == "__main__":
    print_report("ch00 Beginner", run_beginner())

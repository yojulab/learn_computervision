"""ch00 Step 01: 삼원 자극 휘도 변환, 물리적 조도×반사율 모델 및 동시대비 착시 검증.

기능 목적:
    1. 인간의 시각 특성(녹색 채널에 가장 민감함)을 반영한 BT.601 삼원 자극 RGB → 휘도(Y) 변환을 수행합니다.
    2. 영상 형성의 물리 모델인 I(x, y) = L(x, y) × R(x, y) (휘도 = 조도 × 반사율)를 분해한 뒤
       다시 복원하여 수치 오차가 없음을 검증합니다.
    3. 동시대비(Simultaneous Contrast) 착시 패턴을 생성해 배경 밝기(어두움 32 vs 밝음 224)가 달라도
       중앙 패치의 실제 물리적 휘도 값(128)은 완전히 동일함을 정량적으로 확인합니다.

핵심 수식/원리:
    - 삼원 자극 휘도(Luminance): Y = 0.299·R + 0.587·G + 0.114·B
    - 영상 형성 물리 모델: I(x, y) = L(x, y) · R(x, y)  ⇒  R(x, y) = I(x, y) / max(L(x, y), ε)
    - 동시대비(Simultaneous Contrast): 인간 시각은 절대 휘도가 아닌 주변 배경과의 상대 대비로 밝기를 인지합니다.

기존 코드와의 연결점:
    - `01_beginner.py`의 RGB→휘도 Y 변환 및 `I = L × R` 분해·복원 오차 확인 흐름을 독립 모듈로 분리했습니다.
    - `02_expert.py`의 `_simultaneous_contrast_illusion()` 동시대비 착시 검증 로직을 함께 통합해
      물리적 휘도와 지각적 밝기의 차이를 한 번에 실습할 수 있습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def rgb_to_luminance(rgb: np.ndarray) -> np.ndarray:
    """BT.601 가중치를 사용해 RGB 영상을 단일 채널 휘도(Y, float32)로 변환합니다."""
    return (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.float32)


def decompose_illumination_reflectance(lum: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """수평 조명 구배 L(x, y)을 가정해 반사율 R = I / L을 분해하고 L × R로 복원합니다."""
    h, w = lum.shape
    xx = np.linspace(0.35, 1.0, w, dtype=np.float32)[None, :]
    illum = np.broadcast_to(xx, (h, w))
    reflectance = lum / np.maximum(illum, 1e-4)
    reconstructed = np.clip(illum * reflectance, 0.0, 255.0)
    return illum, reflectance, reconstructed


def build_simultaneous_contrast_pattern() -> tuple[np.ndarray, float, float, float]:
    """좌측 어두운 배경(32)과 우측 밝은 배경(224) 위에 동일 휘도(128) 패치를 배치합니다."""
    h, w = 96, 192
    canvas = np.zeros((h, w), dtype=np.uint8)
    canvas[:, : w // 2] = 32
    canvas[:, w // 2 :] = 224
    canvas[32:64, 32:64] = 128
    canvas[32:64, 128:160] = 128

    left_patch_mean = float(canvas[32:64, 32:64].mean())
    right_patch_mean = float(canvas[32:64, 128:160].mean())
    patch_diff = right_patch_mean - left_patch_mean
    return canvas, left_patch_mean, right_patch_mean, patch_diff


def run_step() -> dict:
    """ch00 Step 01 독립 실습을 실행하고 정량 지표를 반환합니다."""
    seed_everything(42)

    # [1단계] 불균일 조명 PCB 영상 로드 및 삼원 자극 RGB → 휘도(Y) 변환
    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    lum = rgb_to_luminance(pcb)

    # [2단계] 물리적 휘도 형성 모델 I = L × R 분해 및 복원 오차 검증
    illum, reflectance, reconstructed = decompose_illumination_reflectance(lum)
    max_recon_err = float(np.max(np.abs(lum - reconstructed)))
    mean_recon_err = float(np.mean(np.abs(lum - reconstructed)))

    # [3단계] 동시대비(Simultaneous Contrast) 착시 패턴 생성 및 패치 동일성 검증
    illusion_img, left_mean, right_mean, patch_diff = build_simultaneous_contrast_pattern()

    # [4단계] 다중 패널 시각화 저장 및 GUI 연결 시 창 표시
    out_path = plot_and_show_panels(
        [
            {"title": "1. Input PCB (RGB)", "image": pcb},
            {"title": "2. Luminance Y (BT.601)", "image": lum, "cmap": "gray"},
            {"title": "3. Illumination L(x,y)", "image": illum, "cmap": "viridis"},
            {"title": "4. Reflectance R = I/L", "image": np.clip(reflectance, 0, 255), "cmap": "gray"},
            {"title": "5. Contrast Illusion (128==128)", "image": illusion_img, "cmap": "gray"},
        ],
        out_name="ch03_step01_luminance_illusion.png",
        suptitle="ch03 Step 01: Luminance, I=L*R Decomposition & Simultaneous Contrast",
    )

    return {
        "step": "step01_luminance_and_illusion",
        "feature": "RGB-to-Luminance(Y), I=L*R physical decomposition, Simultaneous Contrast check",
        "source_image": "data/raw_8bit/pcb_uneven_light.png",
        "image_shape": list(pcb.shape),
        "luminance_mean": round(float(lum.mean()), 3),
        "luminance_std": round(float(lum.std()), 3),
        "illumination_range": [round(float(illum.min()), 3), round(float(illum.max()), 3)],
        "reflectance_mean": round(float(reflectance.mean()), 3),
        "illumination_reflectance_max_err": round(max_recon_err, 6),
        "illumination_reflectance_mean_err": round(mean_recon_err, 6),
        "illusion_shape": list(illusion_img.shape),
        "left_patch_mean": left_mean,
        "right_patch_mean": right_mean,
        "simultaneous_contrast_patch_diff": round(patch_diff, 4),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch00 Step 01: Luminance & Simultaneous Contrast", run_step())

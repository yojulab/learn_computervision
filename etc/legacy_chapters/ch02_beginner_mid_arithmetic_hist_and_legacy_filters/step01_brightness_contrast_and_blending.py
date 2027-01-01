"""ch02 Step 01: 포화 연산(Saturation vs uint8 오버플로우), 명암비 조절 및 두 영상 알파 블렌딩.

기능 목적:
    1. `uint8` 영상에 상수(예: +80)를 더할 때 NumPy 단순 덧셈 `(img + 80)`이 255를 넘어 0부터 다시 도는
       **모듈로 오버플로우(Wrap-around)** 현상과 `cv2.add` / `np.clip` **포화 연산(Saturation)**의 차이를 검증합니다.
    2. 중심 휘도(128)를 기준으로 대비 계수 `alpha`를 곱하는 명암비 조절(`scaleAdd` / `convertScaleAbs` 수식)을 실습합니다.
    3. 서로 다른 두 산업 영상(`pcb_uneven_light.png`, `defect_plate.png`)을 비율 `alpha`로 결합하는
       **알파 블렌딩(`cv2.addWeighted`)** 결과를 시각화합니다.

핵심 수식:
    - 포화 덧셈: `I_sat = min(max(I + β, 0), 255)`  vs  오버플로우: `I_mod = (I + β) mod 256`
    - 명암비 조절: `I_contrast = clip(I + (α - 1)·(I - 128), 0, 255)`
    - 알파 블렌딩: `I_blend = clip(α·I_1 + (1 - α)·I_2 + γ, 0, 255)`
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np

from shared.cv_backend import backend_name, get_cv2, plot_and_show_panels, show_image
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def saturated_add_uint8(img: np.ndarray, delta: int) -> np.ndarray:
    """255 이상을 255로 고정하는 포화 덧셈(cv2.add 또는 np.clip)을 수행합니다."""
    cv2 = get_cv2()
    if cv2 is not None and delta >= 0:
        return cv2.add(img, np.full_like(img, delta, dtype=np.uint8))
    return np.clip(img.astype(np.int16) + delta, 0, 255).astype(np.uint8)


def adjust_contrast_scale_add(img: np.ndarray, alpha: float = 1.6) -> np.ndarray:
    """cv2.scaleAdd 수식(src1 * scale + src2) 개념으로 128 기준 명암비를 조절합니다."""
    cv2 = get_cv2()
    if cv2 is not None:
        # dst = alpha * img + (1 - alpha) * 128 -> scaleAdd(delta_from_128, alpha, base_128)
        f_img = img.astype(np.float32)
        base = np.full_like(f_img, 128.0, dtype=np.float32)
        centered = f_img - 128.0
        out = cv2.scaleAdd(centered, alpha, base)
        return np.clip(out, 0, 255).astype(np.uint8)
    out = 128.0 + alpha * (img.astype(np.float32) - 128.0)
    return np.clip(out, 0, 255).astype(np.uint8)


def alpha_blend(img1: np.ndarray, img2: np.ndarray, alpha: float = 0.65, gamma: float = 0.0) -> np.ndarray:
    """두 영상을 가중합(cv2.addWeighted 또는 NumPy)으로 블렌딩합니다."""
    beta = 1.0 - alpha
    cv2 = get_cv2()
    if cv2 is not None:
        return cv2.addWeighted(img1, alpha, img2, beta, gamma)
    blended = alpha * img1.astype(np.float32) + beta * img2.astype(np.float32) + gamma
    return np.clip(blended, 0, 255).astype(np.uint8)


def run_step() -> dict:
    """ch02 Step 01 독립 실습을 실행하고 산술/명암비/블렌딩 통계 및 시각화 경로를 반환합니다."""
    seed_everything(42)

    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    defect = load_rgb_image("data/raw_8bit/defect_plate.png")

    # [1단계] uint8 모듈로 오버플로우 vs 포화 덧셈(+80) 비교
    delta = 80
    overflow_wrap = (pcb + np.uint8(delta)).astype(np.uint8)  # 255 초과 시 0으로 반전되는 버그 예시
    saturated = saturated_add_uint8(pcb, delta)
    overflow_pixel_ratio = float(np.mean(pcb.astype(np.int16) + delta > 255))

    # [2단계] 명암비 조절 (alpha = 1.6) 및 두 영상 알파 블렌딩 (alpha = 0.6)
    contrast_high = adjust_contrast_scale_add(pcb, alpha=1.6)
    blended_60_40 = alpha_blend(pcb, defect, alpha=0.60, gamma=0.0)

    # [3단계] 5패널 비교 시각화 및 show_image 창 출력
    out_path = plot_and_show_panels(
        [
            {"title": "Original PCB", "image": pcb},
            {"title": f"uint8 Overflow (+{delta})", "image": overflow_wrap},
            {"title": f"Saturated Add (+{delta})", "image": saturated},
            {"title": "Contrast Enhanced (x1.6)", "image": contrast_high},
            {"title": "Alpha Blend (0.6 PCB + 0.4 Plate)", "image": blended_60_40},
        ],
        out_name="ch02_step01_arithmetic_blending.png",
        suptitle="ch02 Step 01: Saturation vs Overflow, Contrast & Alpha Blending",
    )
    imshow_meta = show_image(
        "ch02 Step 01 - Alpha Blended",
        blended_60_40,
        out_name="ch02_step01_blended_only.png",
    )

    return {
        "step": "step01_brightness_contrast_and_blending",
        "feature": "uint8 overflow vs saturated add, scaleAdd contrast, and addWeighted alpha blending",
        "backend": backend_name(),
        "overflow_pixel_ratio": round(overflow_pixel_ratio, 4),
        "overflow_mean": round(float(overflow_wrap.mean()), 2),
        "saturated_mean": round(float(saturated.mean()), 2),
        "contrast_std": round(float(contrast_high.std()), 2),
        "original_std": round(float(pcb.std()), 2),
        "blended_mean": round(float(blended_60_40.mean()), 2),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
        "imshow_saved_path": imshow_meta["saved_path"],
    }


if __name__ == "__main__":
    print_report("ch02 Step 01: Brightness, Contrast & Blending", run_step())

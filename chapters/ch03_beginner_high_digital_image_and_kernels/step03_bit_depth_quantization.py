"""ch00 Step 03: 비트 심도(Bit Depth) 양자화 손실과 의사 윤곽(False Contour) PSNR 정량 분석.

기능 목적:
    1. 8-bit(256계조) PCB 휘도 영상을 6-bit(64계조), 4-bit(16계조), 2-bit(4계조)로 균일 양자화합니다.
    2. 계조 수가 줄어들며 완만한 조명 구배 영역에 계단형 경계인 의사 윤곽(False Contour)이 생기는 현상을
       고유 밝기 레벨 수, MSE, PSNR(dB)로 정량 비교합니다.

핵심 수식/원리:
    - 균일 양자화(Uniform Quantization): step = 256 / 2^b,  Q(I) = floor(I / step) · step + 0.5 · step
    - 평균 제곱 오차(MSE): (1 / HW) Σ (I_ref - I_q)^2
    - 최대 신호 대 잡음비(PSNR): 20 · log10(255 / sqrt(MSE)) [dB]

기존 코드와의 연결점:
    - `01_beginner.py`의 `quantize_uint8()`, `psnr_db()`를 6-bit/4-bit/2-bit 다중 비트 심도로 확장했습니다.
    - `02_expert.py`의 고유 계조 수(`quantized_unique_levels`) 확인 지표를 모든 비트 심도에 적용했습니다.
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


def quantize_uint8(gray: np.ndarray, bits: int) -> np.ndarray:
    """8-bit 회색조 영상을 지정한 비트 심도(bits: 1~8)로 균일 양자화합니다."""
    levels = 2**bits
    step = 256.0 / levels
    return np.clip(np.floor(gray / step) * step + step * 0.5, 0, 255).astype(np.uint8)


def compute_mse_and_psnr(ref: np.ndarray, target: np.ndarray) -> tuple[float, float]:
    """원본 대비 양자화 영상의 MSE와 PSNR(dB)을 계산합니다."""
    mse = float(np.mean((ref.astype(np.float32) - target.astype(np.float32)) ** 2))
    psnr = 99.0 if mse < 1e-8 else float(20.0 * np.log10(255.0 / np.sqrt(mse)))
    return mse, psnr


def false_contour_step_ratio(quantized: np.ndarray) -> float:
    """수평 방향으로 계조가 급격히 바뀌는 경계 픽셀 비율(의사 윤곽 밀도 지표)을 추정합니다."""
    diffs = np.abs(np.diff(quantized.astype(np.int16), axis=1))
    return float((diffs > 0).mean())


def run_step() -> dict:
    """ch00 Step 03 독립 실습을 실행하고 비트 심도별 양자화 지표를 반환합니다."""
    seed_everything(42)

    # [1단계] 원본 8-bit RGB 영상 로드 및 휘도(Y) 기준 영상 생성
    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    lum = (0.299 * pcb[..., 0] + 0.587 * pcb[..., 1] + 0.114 * pcb[..., 2]).astype(np.float32)
    ref_u8 = np.clip(lum, 0, 255).astype(np.uint8)

    # [2단계] 6-bit / 4-bit / 2-bit 양자화 수행 및 계조 수·MSE·PSNR 계산
    bit_results: dict[str, dict[str, float | int]] = {}
    q_imgs: dict[int, np.ndarray] = {}
    for bits in (6, 4, 2):
        q_img = quantize_uint8(lum, bits=bits)
        q_imgs[bits] = q_img
        mse, psnr = compute_mse_and_psnr(ref_u8, q_img)
        bit_results[f"{bits}bit"] = {
            "theoretical_levels": 2**bits,
            "observed_unique_levels": int(len(np.unique(q_img))),
            "mse": round(mse, 3),
            "psnr_db": round(psnr, 2),
            "flat_vs_step_transition_ratio": round(false_contour_step_ratio(q_img), 4),
        }

    # [3단계] 비트 심도가 낮아질수록 PSNR이 단조 감소하는지 검증
    psnr_monotonic = (
        bit_results["6bit"]["psnr_db"]
        > bit_results["4bit"]["psnr_db"]
        > bit_results["2bit"]["psnr_db"]
    )

    # [4단계] 비트 심도별 양자화 영상·PSNR·히스토그램 다중 패널 시각화 저장
    out_path = plot_and_show_panels(
        [
            {"title": "1. Original 8-bit (Y)", "image": ref_u8, "cmap": "gray"},
            {"title": f"2. 6-bit (PSNR {bit_results['6bit']['psnr_db']}dB)", "image": q_imgs[6], "cmap": "gray"},
            {"title": f"3. 4-bit (PSNR {bit_results['4bit']['psnr_db']}dB)", "image": q_imgs[4], "cmap": "gray"},
            {"title": f"4. 2-bit False Contour ({bit_results['2bit']['psnr_db']}dB)", "image": q_imgs[2], "cmap": "gray"},
            {
                "title": "5. PSNR Decay by Bit Depth",
                "x": ["6-bit", "4-bit", "2-bit"],
                "y": [
                    float(bit_results["6bit"]["psnr_db"]),
                    float(bit_results["4bit"]["psnr_db"]),
                    float(bit_results["2bit"]["psnr_db"]),
                ],
                "kind": "bar",
            },
            {"title": "6. 4-bit Quantized Histogram", "hist_gray": q_imgs[4]},
        ],
        out_name="ch03_step03_bit_depth_quantization.png",
        suptitle="ch03 Step 03: Bit Depth Quantization, False Contours & PSNR",
    )

    return {
        "step": "step03_bit_depth_quantization",
        "feature": "8-bit to 6/4/2-bit uniform quantization, False Contour & PSNR analysis",
        "source_image": "data/raw_8bit/pcb_uneven_light.png",
        "original_unique_levels": int(len(np.unique(ref_u8))),
        "bit_depth_metrics": bit_results,
        "psnr_monotonic_decay": bool(psnr_monotonic),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch00 Step 03: Bit Depth & Quantization PSNR", run_step())

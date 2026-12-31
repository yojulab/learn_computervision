"""ch04 Step 03: 2x2 직교 Haar 웨이브릿 분해(LL/LH/HL/HH) 및 Soft-Thresholding 디노이징.

[기능 목적]
16-bit HDR 톤매핑 영상을 기준 신호(Clean)로 삼아 가우시안 노이즈를 주입한 뒤,
2x2 직교 Haar 필터로 저주파 근사(`LL`)와 3방향 고주파 상세(`LH`, `HL`, `HH`)로 분해하고,
고주파 서브밴드에 Soft-Thresholding 수축(Shrinkage)을 적용해 노이즈를 제거하고 PSNR을 측정합니다.

[핵심 수식/원리]
1. 2x2 블록 `(a, b; c, d)`의 2D 직교 Haar 정변환:
   LL = 0.5 * (a + b + c + d)   (저주파 평균 성분)
   LH = 0.5 * (a - b + c - d)   (수평 방향 고주파 변화)
   HL = 0.5 * (a + b - c - d)   (수직 방향 고주파 변화)
   HH = 0.5 * (a - b - c + d)   (대각 방향 고주파 변화)
2. Soft-Thresholding 수축(Donoho-Johnstone 원리):
   S_tau(x) = sign(x) * max(|x| - tau, 0)
3. 직교 역변환으로 원 해상도 영상 복원 및 PSNR 계산:
   PSNR = 10 * log10(1.0 / MSE)

[01_beginner.py / 02_expert.py 와의 연결점]
- `02_expert.py`의 `haar_soft_denoise_2d()` 핵심 알고리즘을 서브밴드 에너지·희소성 진단과 함께 독립 실습합니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_hdr_16bit_image
from shared.env_config import measure_latency, print_report, seed_everything


def _tonemap_hdr(hdr16: np.ndarray, gamma: float = 0.75) -> np.ndarray:
    lo, hi = np.percentile(hdr16, [1.0, 99.0])
    pct = np.clip((hdr16.astype(np.float32) - float(lo)) / max(float(hi - lo), 1.0), 0.0, 1.0)
    log_norm = np.log1p(pct * 9.0) / np.log1p(9.0)
    return np.power(np.clip(log_norm, 0.0, 1.0), gamma).astype(np.float32)


def compute_psnr(clean: np.ndarray, est: np.ndarray) -> float:
    """[0, 1] 정규화 영상 간의 PSNR(dB)을 계산합니다."""
    mse = float(np.mean((clean - est) ** 2))
    return 99.0 if mse < 1e-10 else float(10.0 * np.log10(1.0 / mse))


def haar_decompose_2d(img: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """2x2 직교 Haar 필터로 4개 서브밴드(LL, LH, HL, HH)를 추출합니다."""
    h, w = img.shape
    h2, w2 = (h // 2) * 2, (w // 2) * 2
    x = img[:h2, :w2]
    a, b, c, d = x[0::2, 0::2], x[0::2, 1::2], x[1::2, 0::2], x[1::2, 1::2]
    ll = 0.5 * (a + b + c + d)
    lh = 0.5 * (a - b + c - d)
    hl = 0.5 * (a + b - c - d)
    hh = 0.5 * (a - b - c + d)
    return ll, lh, hl, hh


def haar_reconstruct_2d(
    ll: np.ndarray,
    lh: np.ndarray,
    hl: np.ndarray,
    hh: np.ndarray,
    orig_shape: tuple[int, int],
) -> np.ndarray:
    """4개 서브밴드를 직교 역변환하여 원 영상 크기로 복원합니다."""
    h2, w2 = ll.shape[0] * 2, ll.shape[1] * 2
    out = np.zeros(orig_shape, dtype=np.float32)
    out[0:h2:2, 0:w2:2] = 0.5 * (ll + lh + hl + hh)
    out[0:h2:2, 1:w2:2] = 0.5 * (ll - lh + hl - hh)
    out[1:h2:2, 0:w2:2] = 0.5 * (ll + lh - hl - hh)
    out[1:h2:2, 1:w2:2] = 0.5 * (ll - lh - hl + hh)
    return np.clip(out, 0.0, 1.0)


def run_step(thresh: float = 0.05, noise_sigma: float = 0.06) -> dict:
    """2D Haar 분해, 고주파 Soft-Thresholding 수축, 역변환 PSNR 향상량 측정."""
    seed_everything(42)
    rng = np.random.default_rng(42)

    with measure_latency() as timer:
        # [1단계] HDR 기준 영상 생성 및 가우시안 노이즈 주입
        clean = _tonemap_hdr(load_hdr_16bit_image(), gamma=0.75)
        noisy = np.clip(clean + rng.normal(0.0, noise_sigma, clean.shape).astype(np.float32), 0.0, 1.0)

        # [2단계] 2D Haar 웨이브릿 정변환 (LL, LH, HL, HH)
        ll, lh, hl, hh = haar_decompose_2d(noisy)

        # [3단계] 고주파 서브밴드에만 Soft-Thresholding 수축 적용 (저주파 LL 구조는 보존)
        shrink = lambda arr: np.sign(arr) * np.maximum(np.abs(arr) - thresh, 0.0)
        lhs, hls, hhs = shrink(lh), shrink(hl), shrink(hh)

        # [4단계] 직교 역변환 복원 및 PSNR·고주파 희소성 평가
        denoised = haar_reconstruct_2d(ll, lhs, hls, hhs, noisy.shape)
        noisy_psnr = compute_psnr(clean, noisy)
        haar_psnr = compute_psnr(clean, denoised)
        hh_zero_ratio = float(np.mean(hhs == 0.0))

    # [5단계] Haar 웨이브릿 서브밴드·복원 영상·에너지 수축 비교 패널 시각화 저장
    ll_mean = round(float(np.mean(np.abs(ll))), 4)
    lh_mean = round(float(np.mean(np.abs(lh))), 4)
    hl_mean = round(float(np.mean(np.abs(hl))), 4)
    hh_mean = round(float(np.mean(np.abs(hh))), 4)
    hhs_mean = round(float(np.mean(np.abs(hhs))), 4)

    out_path = plot_and_show_panels(
        [
            {"title": "1. Clean HDR Toned", "image": clean, "cmap": "gray"},
            {"title": f"2. Noisy ({noisy_psnr:.2f} dB)", "image": noisy, "cmap": "gray"},
            {"title": f"3. Haar Denoised ({haar_psnr:.2f} dB)", "image": denoised, "cmap": "gray"},
            {"title": "4. Haar LL (Low-Freq)", "image": ll, "cmap": "gray"},
            {"title": "5. Haar |HH| High-Freq", "image": np.abs(hh), "cmap": "magma"},
            {
                "title": "6. Subband |Mean| Energy",
                "x": ["LL", "LH", "HL", "HH", "HH_sh"],
                "y": [ll_mean, lh_mean, hl_mean, hh_mean, hhs_mean],
                "kind": "bar",
            },
        ],
        out_name="ch07_step03_haar_denoising.png",
        suptitle="ch07 Step 03: 2D Orthogonal Haar Wavelet Soft-Thresholding",
    )

    return {
        "step": "step03",
        "feature": "haar_wavelet_denoising",
        "subband_shape": list(ll.shape),
        "haar_thresh": thresh,
        "subband_abs_mean": {
            "LL": ll_mean,
            "LH_raw": lh_mean,
            "HL_raw": hl_mean,
            "HH_raw": hh_mean,
            "HH_shrunk": hhs_mean,
        },
        "hh_zero_ratio_after_shrink": round(hh_zero_ratio, 4),
        "noisy_psnr": round(noisy_psnr, 3),
        "haar_psnr": round(haar_psnr, 3),
        "psnr_gain_db": round(haar_psnr - noisy_psnr, 3),
        "latency_ms": round(timer.elapsed_ms, 3),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch04 Step 03: 2D Haar Wavelet Denoising", run_step())

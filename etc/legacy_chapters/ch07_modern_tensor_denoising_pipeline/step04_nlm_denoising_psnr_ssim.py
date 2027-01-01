"""ch04 Step 04: Non-Local Means(NLM) 패치 자기유사도 디노이징 및 PSNR·SSIM 평가.

[기능 목적]
영상 내 떨어진 위치에서도 반복되는 텍스처·구조 패치의 자기유사도(Self-Similarity)를
지수 가중 평균으로 결합하는 Non-Local Means(NLM) 디노이징을 수행하고,
단순 오차 기반 PSNR뿐만 아니라 인간 시각의 루미넌스·대비·구조 결합 지표인 SSIM으로
노이즈 영상 및 Haar 웨이브릿 복원 결과와 정량 비교합니다.

[핵심 수식/원리]
1. Non-Local Means 패치 가중치:
   w(p, q) = exp(- ||P(p) - P(q)||^2 / h^2)
   I_nlm(p) = sum_q w(p, q) * I(q) / sum_q w(p, q)
   -> `h`가 클수록 평활화 강도 증가, 작을수록 미세 에지 보존.
2. 구조적 유사도 지수(SSIM):
   SSIM(x, y) = ((2*mu_x*mu_y + C1) * (2*sigma_xy + C2))
                / ((mu_x^2 + mu_y^2 + C1) * (sigma_x^2 + sigma_y^2 + C2))

[01_beginner.py / 02_expert.py 와의 연결점]
- `02_expert.py`의 `nlm_patch_denoise()`, `compute_psnr()`, `compute_ssim()` 로직을
  NLM 품질 평가 전용 실습 스크립트로 분리했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import uniform_filter

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_hdr_16bit_image
from shared.env_config import measure_latency, print_report, seed_everything


def _tonemap_hdr(hdr16: np.ndarray, gamma: float = 0.75) -> np.ndarray:
    lo, hi = np.percentile(hdr16, [1.0, 99.0])
    pct = np.clip((hdr16.astype(np.float32) - float(lo)) / max(float(hi - lo), 1.0), 0.0, 1.0)
    log_norm = np.log1p(pct * 9.0) / np.log1p(9.0)
    return np.power(np.clip(log_norm, 0.0, 1.0), gamma).astype(np.float32)


def compute_psnr(clean: np.ndarray, est: np.ndarray) -> float:
    """픽셀 평균 제곱 오차(MSE) 기반 PSNR(dB) 계산."""
    mse = float(np.mean((clean - est) ** 2))
    return 99.0 if mse < 1e-10 else float(10.0 * np.log10(1.0 / mse))


def compute_ssim(clean: np.ndarray, est: np.ndarray, win_size: int = 5) -> float:
    """루미넌스·대비·구조 국소 통계를 결합한 SSIM(0~1) 계산."""
    c1, c2 = 0.01**2, 0.03**2
    mu_x = uniform_filter(clean, size=win_size)
    mu_y = uniform_filter(est, size=win_size)
    sig_x = np.maximum(uniform_filter(clean * clean, size=win_size) - mu_x * mu_x, 0.0)
    sig_y = np.maximum(uniform_filter(est * est, size=win_size) - mu_y * mu_y, 0.0)
    sig_xy = uniform_filter(clean * est, size=win_size) - mu_x * mu_y
    num = (2.0 * mu_x * mu_y + c1) * (2.0 * sig_xy + c2)
    den = (mu_x * mu_x + mu_y * mu_y + c1) * (sig_x + sig_y + c2)
    return float(np.mean(num / np.maximum(den, 1e-8)))


def nlm_patch_denoise(img: np.ndarray, search_r: int = 2, h_param: float = 0.09) -> np.ndarray:
    """패치 MSE 거리 기반 벡터화 Non-Local Means 디노이징."""
    padded = np.pad(img, search_r, mode="reflect")
    h, w = img.shape
    acc = np.zeros((h, w), dtype=np.float32)
    wsum = np.zeros((h, w), dtype=np.float32)
    inv_h2 = 1.0 / max(h_param * h_param, 1e-6)

    for dy in range(-search_r, search_r + 1):
        for dx in range(-search_r, search_r + 1):
            shifted = padded[search_r + dy : search_r + dy + h, search_r + dx : search_r + dx + w]
            # 3x3 국소 패치 간 평균 제곱 오차로 구조 유사도 측정
            patch_dist = uniform_filter((img - shifted) ** 2, size=3, mode="reflect")
            weight = np.exp(-patch_dist * inv_h2)
            acc += weight * shifted
            wsum += weight
    return np.clip(acc / np.maximum(wsum, 1e-6), 0.0, 1.0)


def _haar_quick(img: np.ndarray, thresh: float = 0.05) -> np.ndarray:
    h, w = img.shape
    h2, w2 = (h // 2) * 2, (w // 2) * 2
    x = img[:h2, :w2]
    a, b, c, d = x[0::2, 0::2], x[0::2, 1::2], x[1::2, 0::2], x[1::2, 1::2]
    ll = 0.5 * (a + b + c + d)
    shrink = lambda arr: np.sign(arr) * np.maximum(np.abs(arr) - thresh, 0.0)
    lhs = shrink(0.5 * (a - b + c - d))
    hls = shrink(0.5 * (a + b - c - d))
    hhs = shrink(0.5 * (a - b - c + d))
    out = img.copy()
    out[0:h2:2, 0:w2:2] = 0.5 * (ll + lhs + hls + hhs)
    out[0:h2:2, 1:w2:2] = 0.5 * (ll - lhs + hls - hhs)
    out[1:h2:2, 0:w2:2] = 0.5 * (ll + lhs - hls - hhs)
    out[1:h2:2, 1:w2:2] = 0.5 * (ll - lhs - hls + hhs)
    return np.clip(out, 0.0, 1.0)


def run_step(search_r: int = 2, h_param: float = 0.09, noise_sigma: float = 0.06) -> dict:
    """NLM 디노이징 수행 및 노이즈/Haar/NLM 간 PSNR·SSIM 비교 리포트 반환."""
    seed_everything(42)
    rng = np.random.default_rng(42)

    with measure_latency() as timer:
        # [1단계] HDR 톤매핑 기준 영상과 노이즈 영상 준비
        clean = _tonemap_hdr(load_hdr_16bit_image(), gamma=0.75)
        noisy = np.clip(clean + rng.normal(0.0, noise_sigma, clean.shape).astype(np.float32), 0.0, 1.0)

        # [2단계] Haar 베이스라인 및 NLM 디노이징 실행
        den_haar = _haar_quick(noisy, thresh=0.05)
        den_nlm = nlm_patch_denoise(noisy, search_r=search_r, h_param=h_param)

        # [3단계] PSNR 및 SSIM 정량 비교
        noisy_psnr, noisy_ssim = compute_psnr(clean, noisy), compute_ssim(clean, noisy)
        haar_psnr, haar_ssim = compute_psnr(clean, den_haar), compute_ssim(clean, den_haar)
        nlm_psnr, nlm_ssim = compute_psnr(clean, den_nlm), compute_ssim(clean, den_nlm)

    # [4단계] Clean / Noisy / Haar / NLM 복원 영상 및 PSNR·SSIM 비교 패널 저장
    out_path = plot_and_show_panels(
        [
            {"title": "1. Clean Reference", "image": clean, "cmap": "gray"},
            {"title": f"2. Noisy ({noisy_psnr:.2f}dB)", "image": noisy, "cmap": "gray"},
            {"title": f"3. Haar ({haar_psnr:.2f}dB)", "image": den_haar, "cmap": "gray"},
            {"title": f"4. NLM ({nlm_psnr:.2f}dB)", "image": den_nlm, "cmap": "gray"},
            {
                "title": "5. PSNR (dB) Comparison",
                "x": ["Noisy", "Haar", "NLM"],
                "y": [round(noisy_psnr, 2), round(haar_psnr, 2), round(nlm_psnr, 2)],
                "kind": "bar",
            },
            {
                "title": "6. SSIM Comparison",
                "x": ["Noisy", "Haar", "NLM"],
                "y": [round(noisy_ssim, 4), round(haar_ssim, 4), round(nlm_ssim, 4)],
                "kind": "bar",
            },
        ],
        out_name="ch07_step04_nlm_psnr_ssim.png",
        suptitle="ch07 Step 04: Non-Local Means vs Haar Denoising (PSNR & SSIM)",
    )

    return {
        "step": "step04",
        "feature": "nlm_denoising_psnr_ssim",
        "nlm_params": {"search_radius": search_r, "patch_size": 3, "h_param": h_param},
        "noisy": {"psnr": round(noisy_psnr, 3), "ssim": round(noisy_ssim, 4)},
        "haar": {"psnr": round(haar_psnr, 3), "ssim": round(haar_ssim, 4)},
        "nlm": {"psnr": round(nlm_psnr, 3), "ssim": round(nlm_ssim, 4)},
        "nlm_gain_over_noisy": {
            "psnr_db": round(nlm_psnr - noisy_psnr, 3),
            "ssim": round(nlm_ssim - noisy_ssim, 4),
        },
        "latency_ms": round(timer.elapsed_ms, 3),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch04 Step 04: NLM Denoising & PSNR/SSIM", run_step())

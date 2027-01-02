# %% [markdown]
# # 03. 공간 도메인 노이즈 필터 비교 (Mean · Gaussian · Median · Bilateral)
#
# 합성 부품 이미지에 **Gaussian 노이즈**와 **Salt-and-Pepper(점) 노이즈**를 각각 주입한 뒤
# Mean(`blur`), `GaussianBlur`, `medianBlur`, `bilateralFilter`의 노이즈 제거력과
# 에지 보존력을 PSNR 지표로 비교합니다.

# %%
from __future__ import annotations

import sys
from pathlib import Path

# 저장소 루트를 찾아 sys.path에 추가해 공통 모듈(shared.*)을 임포트합니다.
_start = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd().resolve()
REPO_ROOT = next((p for p in (_start, *_start.parents) if (p / "shared").is_dir()), _start)
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cv2
import numpy as np

from shared.config import OUTPUT_DIR, SAMPLES_DIR, ensure_samples, set_seed
from shared.viz_utils import save_comparison_grid


def compute_psnr(ref: np.ndarray, target: np.ndarray) -> float:
    """두 8-bit 이미지 간의 PSNR(dB)을 계산합니다."""
    mse = float(np.mean((ref.astype(np.float32) - target.astype(np.float32)) ** 2))
    return float("inf") if mse == 0.0 else float(10.0 * np.log10((255.0**2) / mse))


def add_salt_pepper(img: np.ndarray, prob: float = 0.03) -> np.ndarray:
    """지정 확률로 Salt(255)/Pepper(0) 충동 노이즈를 주입합니다."""
    noisy = img.copy()
    rng = np.random.default_rng(42)
    mask = rng.random(img.shape[:2])
    noisy[mask < prob / 2.0] = 0
    noisy[mask > 1.0 - prob / 2.0] = 255
    return noisy


set_seed(42)
ensure_samples()
out_dir = OUTPUT_DIR / "ch03_histogram_filter" / "03_noise_filters"
out_dir.mkdir(parents=True, exist_ok=True)

clean = cv2.imread(str(SAMPLES_DIR / "part_lowlight.png"), cv2.IMREAD_COLOR)
if clean is None:
    raise FileNotFoundError("part_lowlight.png 이미지를 읽을 수 없습니다.")

# %%
# Salt & Pepper 노이즈 테스트 (점 노이즈는 중앙값 기반 Median 필터가 가장 강합니다)
sp_noisy = add_salt_pepper(clean, prob=0.04)
sp_mean = cv2.blur(sp_noisy, (5, 5))
sp_gauss = cv2.GaussianBlur(sp_noisy, (5, 5), sigmaX=1.2)
sp_median = cv2.medianBlur(sp_noisy, 5)
# Bilateral 필터는 거리(sigmaSpace)와 색 차이(sigmaColor)를 함께 고려해 경계선을 보존합니다.
sp_bilat = cv2.bilateralFilter(sp_noisy, d=7, sigmaColor=65, sigmaSpace=65)

print("=== Salt & Pepper Noise (p=0.04) PSNR ===")
for label, im in [
    ("Noisy", sp_noisy),
    ("Mean 5x5", sp_mean),
    ("Gaussian 5x5", sp_gauss),
    ("Median 5x5", sp_median),
    ("Bilateral", sp_bilat),
]:
    print(f"  {label:<14}: {compute_psnr(clean, im):6.2f} dB")

grid_path = save_comparison_grid(
    images=[sp_noisy, sp_mean, sp_gauss, sp_median, sp_bilat],
    titles=[
        f"S&P Noisy ({compute_psnr(clean, sp_noisy):.1f}dB)",
        f"Mean ({compute_psnr(clean, sp_mean):.1f}dB)",
        f"Gaussian ({compute_psnr(clean, sp_gauss):.1f}dB)",
        f"Median ({compute_psnr(clean, sp_median):.1f}dB)",
        f"Bilateral ({compute_psnr(clean, sp_bilat):.1f}dB)",
    ],
    out_path=out_dir / "comparison_noise_filters.png",
    suptitle="Ch03-03: Spatial Denoising Filters on Salt & Pepper Noise",
    cols=5,
)
print(f"[완료] 노이즈 필터 비교 저장: {grid_path}")

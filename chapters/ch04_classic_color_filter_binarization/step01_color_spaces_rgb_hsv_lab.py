"""ch01 Step 01: RGB/BGR 채널 순서 확인, Gray/HSV/CIE-LAB 변환 및 납땜 패드 색상 마스크.

기능 목적:
    1. 디스크에서 로드한 RGB 영상(`pcb_uneven_light.png`)과 OpenCV 기본 순서인 BGR 배열 간의
       채널 반전(`rgb[..., ::-1]`) 일치 여부를 확인합니다.
    2. RGB 영상을 Gray(BT.601), HSV(색상 H: 0~360°, 채도 S: 0~1, 명도 V: 0~1),
       지각 균일 색공간 CIE-LAB(D65 광원 기준 L*: 0~100, a*, b*)으로 변환합니다.
    3. 조명 밝기(V)와 분리된 HSV 색상(H)·채도(S) 임계치를 적용해 구리/금색 납땜 패드(Solder Pad) 영역을 마스킹합니다.

핵심 수식/원리:
    - Gray: Y = 0.299·R + 0.587·G + 0.114·B
    - HSV 색상(H): 주채널(R/G/B) 최댓값 기준 60° 간격 원통 좌표계 → 조도 변화에 강인한 색상 분리 가능
    - CIE L*a*b*: sRGB 선형화 → XYZ(D65) 변환 → 비선형 세제곱근 정규화로 밝기(L*)와 색도(a*, b*) 완전 분리

기존 코드와의 연결점:
    - `01_beginner.py`의 `rgb_to_gray()`와 BGR 채널 검증을 포함하고,
      `02_expert.py`의 `rgb_to_gray_hsv_lab()` 및 납땜 패드 HSV 마스크 로직을 독립 모듈로 분리했습니다.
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


def rgb_to_gray_hsv_lab(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """uint8 RGB 영상을 Gray(0~255), HSV(H:0~360, S/V:0~1), CIE-LAB(D65)으로 변환합니다."""
    f = rgb.astype(np.float32) / 255.0
    gray = (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]) * 255.0

    # [HSV 변환] R, G, B 최댓값/최솟값 차이(delta)로 색상각(H) 및 채도(S) 계산
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin
    h = np.zeros_like(cmax)
    nz = delta > 1e-6
    h[nz & (cmax == r)] = (60.0 * ((g[nz & (cmax == r)] - b[nz & (cmax == r)]) / delta[nz & (cmax == r)])) % 360.0
    h[nz & (cmax == g)] = 60.0 * (((b[nz & (cmax == g)] - r[nz & (cmax == g)]) / delta[nz & (cmax == g)]) + 2.0)
    h[nz & (cmax == b)] = 60.0 * (((r[nz & (cmax == b)] - g[nz & (cmax == b)]) / delta[nz & (cmax == b)]) + 4.0)
    s = np.where(cmax > 1e-6, delta / np.maximum(cmax, 1e-6), 0.0)
    hsv = np.stack([h, s, cmax], axis=-1)

    # [CIE-LAB 변환] sRGB 역감마 선형화 -> D65 XYZ 변환 -> L*a*b* 비선형 매핑
    lin = np.where(f <= 0.04045, f / 12.92, ((f + 0.055) / 1.055) ** 2.4)
    x = (0.4124564 * lin[..., 0] + 0.3575761 * lin[..., 1] + 0.1804375 * lin[..., 2]) / 0.95047
    y = (0.2126729 * lin[..., 0] + 0.7151522 * lin[..., 1] + 0.0721750 * lin[..., 2]) / 1.00000
    z = (0.0193339 * lin[..., 0] + 0.1191920 * lin[..., 1] + 0.9503041 * lin[..., 2]) / 1.08883

    eps = 216.0 / 24389.0
    kappa = 24389.0 / 27.0

    def _f(t: np.ndarray) -> np.ndarray:
        return np.where(t > eps, np.cbrt(t), (kappa * t + 16.0) / 116.0)

    fx, fy, fz = _f(x), _f(y), _f(z)
    l_star = 116.0 * fy - 16.0
    a_star = 500.0 * (fx - fy)
    b_star = 200.0 * (fy - fz)
    lab = np.stack([l_star, a_star, b_star], axis=-1)
    return np.clip(gray, 0, 255).astype(np.float32), hsv, lab


def run_step() -> dict:
    """ch01 Step 01 독립 실습을 실행하고 색공간별 통계를 반환합니다."""
    seed_everything(42)

    # [1단계] PCB 영상 로드 및 RGB ↔ BGR 채널 반전 일치성 검증
    rgb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    bgr = rgb[..., ::-1]
    bgr_matches = bool(np.array_equal(bgr[..., 0], rgb[..., 2]))

    # [2단계] Gray / HSV / CIE-LAB 색공간 변환
    gray, hsv, lab = rgb_to_gray_hsv_lab(rgb)

    # [3단계] HSV 색상 범위(H: 25°~75°, S >= 0.35)로 구리/금색 납땜 패드 마스크 추출
    solder_mask = (hsv[..., 0] >= 25.0) & (hsv[..., 0] <= 75.0) & (hsv[..., 1] >= 0.35)
    # 녹색 PCB 기판(H: 90°~170°, S >= 0.25) 마스크 참고 비교
    substrate_mask = (hsv[..., 0] >= 90.0) & (hsv[..., 0] <= 170.0) & (hsv[..., 1] >= 0.25)

    # [4단계] 색공간 채널 및 HSV 마스킹 결과 다중 패널 시각화 저장
    out_path = plot_and_show_panels(
        [
            {"title": "1. Input PCB (RGB)", "image": rgb},
            {"title": "2. Grayscale (BT.601)", "image": gray, "cmap": "gray"},
            {"title": "3. HSV Hue (0-360 deg)", "image": hsv[..., 0], "cmap": "hsv"},
            {"title": "4. CIE-LAB L* Lightness", "image": lab[..., 0], "cmap": "gray"},
            {"title": "5. Solder Pad Mask (HSV)", "image": solder_mask, "cmap": "gray"},
            {"title": "6. Green Substrate Mask", "image": substrate_mask, "cmap": "gray"},
        ],
        out_name="ch04_step01_color_spaces.png",
        suptitle="ch04 Step 01: RGB / Gray / HSV / CIE-LAB & Solder Pad Mask",
    )

    return {
        "step": "step01_color_spaces_rgb_hsv_lab",
        "feature": "RGB/BGR channel order, Gray/HSV/CIE-LAB conversion & HSV solder pad mask",
        "source_image": "data/raw_8bit/pcb_uneven_light.png",
        "rgb_shape": list(rgb.shape),
        "bgr_channel0_matches_rgb_blue": bgr_matches,
        "gray_mean": round(float(gray.mean()), 3),
        "hsv_hue_mean_deg": round(float(hsv[..., 0].mean()), 2),
        "hsv_sat_mean": round(float(hsv[..., 1].mean()), 4),
        "lab_l_range": [round(float(lab[..., 0].min()), 2), round(float(lab[..., 0].max()), 2)],
        "lab_a_mean": round(float(lab[..., 1].mean()), 3),
        "lab_b_mean": round(float(lab[..., 2].mean()), 3),
        "hsv_solder_mask_ratio": round(float(solder_mask.mean()), 4),
        "hsv_solder_pixels": int(solder_mask.sum()),
        "hsv_substrate_mask_ratio": round(float(substrate_mask.mean()), 4),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch01 Step 01: Color Spaces (RGB/BGR/HSV/LAB)", run_step())

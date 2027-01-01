"""ch02 Step 02: 256빈 히스토그램 직접 캔버스 렌더링 및 명암비 스트레칭(Histogram Stretching).

기능 목적:
    1. 그레이스케일 영상의 화소 밝기 분포(0~255, 256빈)를 `cv2.calcHist`(또는 `np.histogram`)로 집계합니다.
    2. 집계된 빈도를 OpenCV `cv2.line` / Pillow `ImageDraw.line`으로 **256×160 흰 캔버스 위 막대 그래프 영상**으로
       직접 그려 OpenCV 기초 실습(레거시 `draw_histogram`)을 재현합니다.
    3. 최소-최대 선형 스트레칭(Min-Max Histogram Stretching)을 적용해 저대비(흐릿한) 영상의
       동적 범위(Dynamic Range)와 표준편차(contrast)가 어떻게 확장되는지 전후 비교 시각화합니다.

핵심 수식:
    - 히스토그램 스트레칭: `I_stretch(y, x) = ((I(y, x) - I_min) / max(I_max - I_min, 1)) × 255`
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image, ImageDraw

from shared.cv_backend import backend_name, get_cv2, plot_and_show_panels, show_image
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def compute_hist_256(gray: np.ndarray) -> np.ndarray:
    """그레이스케일 uint8 영상의 256빈 밝기 히스토그램(1D float32)을 계산합니다."""
    cv2 = get_cv2()
    if cv2 is not None:
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        return hist.ravel().astype(np.float32)
    hist, _ = np.histogram(gray.ravel(), bins=256, range=(0, 256))
    return hist.astype(np.float32)


def render_histogram_canvas(hist: np.ndarray, height: int = 160, color: tuple[int, int, int] = (36, 98, 210)) -> np.ndarray:
    """256빈 히스토그램 배열을 256×height RGB 막대그래프 이미지로 직접 렌더링합니다."""
    width = 256
    canvas = np.full((height, width, 3), 248, dtype=np.uint8)
    mx = max(float(hist.max()), 1.0)
    norm_h = (hist / mx) * (height - 14)

    cv2 = get_cv2()
    if cv2 is not None:
        for x in range(width):
            bar_top = int(round(height - 1 - norm_h[x]))
            cv2.line(canvas, (x, height - 1), (x, bar_top), color, thickness=1)
        return canvas

    pil_img = Image.fromarray(canvas)
    draw = ImageDraw.Draw(pil_img)
    for x in range(width):
        bar_top = int(round(height - 1 - norm_h[x]))
        draw.line([(x, height - 1), (x, bar_top)], fill=color, width=1)
    return np.asarray(pil_img, dtype=np.uint8)


def stretch_histogram(gray: np.ndarray, low_pct: float = 1.0, high_pct: float = 99.0) -> np.ndarray:
    """퍼센타일 기반(1%~99%) 로버스트 히스토그램 스트레칭으로 극단 이상치(S&P 노이즈)의 영향을 억제합니다."""
    lo, hi = np.percentile(gray, [low_pct, high_pct])
    denom = max(float(hi - lo), 1.0)
    stretched = ((gray.astype(np.float32) - float(lo)) / denom) * 255.0
    return np.clip(stretched, 0, 255).astype(np.uint8)


def run_step() -> dict:
    """ch02 Step 02 독립 실습을 실행하고 스트레칭 전후 히스토그램 통계를 반환합니다."""
    seed_everything(42)

    # [1단계] 불균일 조명 PCB 영상을 그레이스케일로 변환한 뒤, 의도적인 저대비(좁은 계조) 입력 생성
    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    gray_full = np.clip(0.299 * pcb[..., 0] + 0.587 * pcb[..., 1] + 0.114 * pcb[..., 2], 0, 255).astype(np.uint8)
    low_contrast = np.clip(gray_full.astype(np.float32) * 0.42 + 68.0, 0, 255).astype(np.uint8)

    # [2단계] 히스토그램 스트레칭 적용 및 전후 256빈 히스토그램 계산
    stretched = stretch_histogram(low_contrast, low_pct=1.0, high_pct=99.0)
    hist_before = compute_hist_256(low_contrast)
    hist_after = compute_hist_256(stretched)

    # [3단계] 256빈 막대 캔버스 직접 렌더링 + matplotlib 분포 플롯 병행 시각화
    bar_before = render_histogram_canvas(hist_before, color=(210, 82, 62))
    bar_after = render_histogram_canvas(hist_after, color=(38, 150, 105))

    out_path = plot_and_show_panels(
        [
            {"title": "Low-Contrast Input", "image": low_contrast, "cmap": "gray"},
            {"title": "256-bin Canvas (Before)", "image": bar_before},
            {"title": "Dist Plot (Before)", "hist_gray": low_contrast},
            {"title": "Stretched Output", "image": stretched, "cmap": "gray"},
            {"title": "256-bin Canvas (After)", "image": bar_after},
            {"title": "Dist Plot (After)", "hist_gray": stretched},
        ],
        out_name="ch02_step02_histogram_stretching.png",
        suptitle="ch02 Step 02: Direct Histogram Canvas & Contrast Stretching",
    )
    imshow_meta = show_image(
        "ch02 Step 02 - Stretched Gray",
        stretched,
        out_name="ch02_step02_stretched_only.png",
    )

    return {
        "step": "step02_draw_histogram_and_stretching",
        "feature": "256-bin histogram direct canvas rendering + percentile histogram stretching",
        "backend": backend_name(),
        "before_std": round(float(low_contrast.std()), 2),
        "after_std": round(float(stretched.std()), 2),
        "before_range": [int(low_contrast.min()), int(low_contrast.max())],
        "after_range": [int(stretched.min()), int(stretched.max())],
        "nonzero_bins_before": int(np.sum(hist_before > 0)),
        "nonzero_bins_after": int(np.sum(hist_after > 0)),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
        "imshow_saved_path": imshow_meta["saved_path"],
    }


if __name__ == "__main__":
    print_report("ch02 Step 02: Histogram Canvas & Stretching", run_step())

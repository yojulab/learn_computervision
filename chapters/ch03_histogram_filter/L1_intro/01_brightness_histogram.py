# %% [markdown]
# # 01. 밝기 조절과 히스토그램 분석 (Brightness, Contrast & Histogram)
#
# 저조도/불균일 조명 부품 이미지(`part_lowlight.png`)의 포화(Saturated) 가산/곱셈 연산을
# NumPy 단순 모듈로 오버플로우와 비교하고, Grayscale 및 BGR 256-bin 히스토그램을 저장합니다.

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
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from shared.config import OUTPUT_DIR, SAMPLES_DIR, ensure_samples
from shared.viz_utils import save_comparison_grid


ensure_samples()
out_dir = OUTPUT_DIR / "ch03_histogram_filter" / "01_brightness_histogram"
out_dir.mkdir(parents=True, exist_ok=True)

img_bgr = cv2.imread(str(SAMPLES_DIR / "part_lowlight.png"), cv2.IMREAD_COLOR)
if img_bgr is None:
    raise FileNotFoundError("part_lowlight.png 이미지를 읽을 수 없습니다.")
gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

# %%
# uint8 오버플로우(255를 넘으면 0부터 다시 도는 현상) vs OpenCV 포화 연산(255로 고정)
overflow_bright = gray + np.uint8(80)
safe_bright = cv2.add(gray, 80)
# convertScaleAbs: alpha(대비 배율) * pixel + beta(밝기 오프셋) 후 uint8로 포화 변환
contrast_alpha = cv2.convertScaleAbs(gray, alpha=1.35, beta=15)

print(
    f"원본 평균={gray.mean():.1f} | 오버플로우(+80)={overflow_bright.mean():.1f} | "
    f"포화연산(+80)={safe_bright.mean():.1f} | 대비(1.35x+15)={contrast_alpha.mean():.1f}"
)

grid_path = save_comparison_grid(
    images=[gray, overflow_bright, safe_bright, contrast_alpha],
    titles=[
        "Original Gray",
        "uint8 Overflow (+80)",
        "cv2.add Saturate (+80)",
        "alpha=1.35, beta=15",
    ],
    out_path=out_dir / "comparison_brightness.png",
    suptitle="Ch03-01: Brightness Saturation vs uint8 Overflow",
    cols=4,
)

# %%
# Grayscale & BGR 히스토그램 저장
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
hist_gray = cv2.calcHist([gray], [0], None, [256], [0, 256])
axes[0].plot(hist_gray, color="black", linewidth=1.3, label="Original Gray")
hist_safe = cv2.calcHist([contrast_alpha], [0], None, [256], [0, 256])
axes[0].plot(hist_safe, color="tab:orange", linewidth=1.1, linestyle="--", label="Adjusted")
axes[0].set_title("Grayscale Histogram (256 bins)")
axes[0].set_xlim(0, 255)
axes[0].legend(fontsize=8)
axes[0].grid(alpha=0.25)

for ch_idx, (color, label) in enumerate([("blue", "B"), ("green", "G"), ("red", "R")]):
    hist_c = cv2.calcHist([img_bgr], [ch_idx], None, [256], [0, 256])
    axes[1].plot(hist_c, color=color, linewidth=1.2, label=label)
axes[1].set_title("BGR Color Histogram")
axes[1].set_xlim(0, 255)
axes[1].legend(fontsize=8)
axes[1].grid(alpha=0.25)

fig.tight_layout()
hist_path = out_dir / "histogram_plot.png"
fig.savefig(hist_path, dpi=120, bbox_inches="tight")
plt.close(fig)

print(f"[완료] 밝기 비교 저장: {grid_path}")
print(f"[완료] 히스토그램 저장: {hist_path}")

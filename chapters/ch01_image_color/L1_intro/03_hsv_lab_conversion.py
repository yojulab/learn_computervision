# %% [markdown]
# # 03. HSV & CIE-LAB 색 공간 변환과 채널 해석
#
# 조명 변화에 민감한 RGB/BGR 대신, 색상·채도·명도를 분리하는 **HSV**와
# 지각적 균일성을 제공하는 **CIE-LAB** 색 공간으로 변환하고 각 채널의 분포를 시각화합니다.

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

from shared.config import OUTPUT_DIR, SAMPLES_DIR, ensure_samples
from shared.viz_utils import save_comparison_grid


ensure_samples()
out_dir = OUTPUT_DIR / "ch01_image_color" / "03_hsv_lab_conversion"
out_dir.mkdir(parents=True, exist_ok=True)

img_bgr = cv2.imread(str(SAMPLES_DIR / "part_lowlight.png"), cv2.IMREAD_COLOR)
if img_bgr is None:
    raise FileNotFoundError("part_lowlight.png 이미지를 읽을 수 없습니다.")

# %%
# OpenCV 8-bit HSV 범위: H=[0, 179], S=[0, 255], V=[0, 255]
img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
h_ch, s_ch, v_ch = cv2.split(img_hsv)

# OpenCV 8-bit LAB 범위: L=[0, 255], A=[0, 255] (128=중립), B=[0, 255] (128=중립)
img_lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
l_ch, a_ch, b_ch = cv2.split(img_lab)

# %%
for name, ch in [
    ("H (0..179)", h_ch),
    ("S (0..255)", s_ch),
    ("V (0..255)", v_ch),
    ("L (0..255)", l_ch),
    ("A (128=neutral)", a_ch),
    ("B (128=neutral)", b_ch),
]:
    print(
        f"[{name:<15}] min={int(ch.min()):3d}  max={int(ch.max()):3d}  "
        f"mean={float(ch.mean()):6.2f}  std={float(ch.std()):6.2f}"
    )

# Hue 채널(0~179)을 0~255 범위로 늘린 뒤 컬러맵을 입혀 색상 분포를 한눈에 봅니다.
h_scaled = (h_ch.astype(np.float32) * (255.0 / 179.0)).astype(np.uint8)
h_vis = cv2.applyColorMap(h_scaled, cv2.COLORMAP_HSV)

grid_path = save_comparison_grid(
    images=[img_bgr, h_vis, s_ch, v_ch, img_bgr, l_ch, a_ch, b_ch],
    titles=[
        "Original BGR",
        "HSV: H (Hue Colormap)",
        "HSV: S (Saturation)",
        "HSV: V (Value)",
        "Original BGR",
        "LAB: L (Lightness)",
        "LAB: A (Green-Red)",
        "LAB: B (Blue-Yellow)",
    ],
    out_path=out_dir / "comparison_hsv_lab.png",
    suptitle="Ch01-03: HSV & CIE-LAB Channel Decomposition",
    cols=4,
)
print(f"[완료] HSV/LAB 비교 그리드 저장: {grid_path}")

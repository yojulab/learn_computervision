# %% [markdown]
# # 02. 모폴로지 연산 (Erode / Dilate / Open / Close / Gradient)
# 이진 엣지/마스크의 노이즈 제거와 끊어진 경계 연결을 위한 핵심 모폴로지 연산을 비교합니다.

# %%
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np

# 저장소 루트를 찾아 sys.path에 추가해 공통 모듈(shared.*)을 임포트합니다.
_start = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd().resolve()
REPO_ROOT = next((p for p in (_start, *_start.parents) if (p / "shared").is_dir()), _start)
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples  # noqa: E402
from shared.viz_utils import save_comparison_grid, save_image  # noqa: E402

# %%
samples_dir = ensure_samples()
img_bgr = cv2.imread(str(samples_dir / "part_lowlight.png"))
if img_bgr is None:
    raise FileNotFoundError("part_lowlight.png 로드 실패")

gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
blur = cv2.GaussianBlur(gray, (5, 5), 1.0)
binary = cv2.adaptiveThreshold(
    blur,
    255,
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY_INV,
    21,
    5,
)

# %%
# 구조 요소(커널): 사각형은 직선 경계, 타원은 둥근 결함·노이즈 정리에 유리합니다.
kernel_rect = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
kernel_ellipse = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

# 침식(erode)·팽창(dilate)·열기(점 잡음 제거)·닫기(빈틈 채우기)·그래디언트(윤곽 추출)
eroded = cv2.erode(binary, kernel_rect, iterations=1)
dilated = cv2.dilate(binary, kernel_rect, iterations=1)
opened = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel_rect)
closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel_ellipse)
gradient = cv2.morphologyEx(closed, cv2.MORPH_GRADIENT, kernel_rect)

# %%
out_dir = OUTPUT_DIR / "ch04" / "l1_02_morphology"
out_dir.mkdir(parents=True, exist_ok=True)
save_image(closed, out_dir / "closed_mask.png")
grid_path = save_comparison_grid(
    images=[binary, eroded, dilated, opened, closed, gradient],
    titles=[
        "Adaptive Binary",
        "Erode (3x3)",
        "Dilate (3x3)",
        "Open (noise drop)",
        "Close (fill gap)",
        "Morph Gradient",
    ],
    out_path=out_dir / "morphology_grid.png",
    suptitle="Ch04 L1-02: Morphology Operations",
    cols=3,
)

for label, mask in [
    ("binary", binary),
    ("erode", eroded),
    ("dilate", dilated),
    ("open", opened),
    ("close", closed),
    ("gradient", gradient),
]:
    fg_pct = float(np.count_nonzero(mask)) / mask.size * 100.0
    print(f"[morph] {label:8s}: foreground = {fg_pct:.2f}%")
print(f"[done] 저장 완료: {grid_path}")

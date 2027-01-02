# %% [markdown]
# # 01. Sobel / Scharr / Canny 엣지 검출 기초
# 제조 부품(`part_lowlight.png`)에서 1차 미분(Sobel, Scharr)과 다단계 Canny 엣지 검출을
# 비교하고 결과를 헤드리스 그리드 이미지로 저장합니다.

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
blurred = cv2.GaussianBlur(gray, (5, 5), 1.2)

# %%
# Sobel X/Y 및 크기(magnitude): 음수 미분값 손실을 막기 위해 CV_64F로 계산합니다.
sobel_x = cv2.Sobel(blurred, cv2.CV_64F, 1, 0, ksize=3)
sobel_y = cv2.Sobel(blurred, cv2.CV_64F, 0, 1, ksize=3)
sobel_mag = cv2.magnitude(sobel_x, sobel_y)
sobel_u8 = np.clip(sobel_mag / max(sobel_mag.max(), 1e-6) * 255.0, 0, 255).astype(np.uint8)

# Scharr (회전 대칭성이 우수한 3x3 커널)
scharr_x = cv2.Scharr(blurred, cv2.CV_64F, 1, 0)
scharr_y = cv2.Scharr(blurred, cv2.CV_64F, 0, 1)
scharr_mag = cv2.magnitude(scharr_x, scharr_y)
scharr_u8 = np.clip(scharr_mag / max(scharr_mag.max(), 1e-6) * 255.0, 0, 255).astype(np.uint8)

# %%
# Canny 다중 임계값 비교 (영상 중앙값의 0.66배/1.33배를 쓰는 자동 임계값 포함)
canny_tight = cv2.Canny(blurred, 80, 180)
canny_loose = cv2.Canny(blurred, 30, 100)

median_val = float(np.median(blurred))
auto_low = int(max(0, 0.66 * median_val))
auto_high = int(min(255, 1.33 * median_val))
canny_auto = cv2.Canny(blurred, auto_low, auto_high)

# %%
out_dir = OUTPUT_DIR / "ch04" / "l1_01_sobel_canny"
out_dir.mkdir(parents=True, exist_ok=True)
save_image(canny_auto, out_dir / "canny_auto.png")
grid_path = save_comparison_grid(
    images=[gray, sobel_u8, scharr_u8, canny_tight, canny_loose, canny_auto],
    titles=[
        "Grayscale",
        "Sobel Magnitude",
        "Scharr Magnitude",
        "Canny (80, 180)",
        "Canny (30, 100)",
        f"Canny Auto ({auto_low}, {auto_high})",
    ],
    out_path=out_dir / "edge_comparison_grid.png",
    suptitle="Ch04 L1-01: Sobel vs Scharr vs Canny",
    cols=3,
)

for name, edge in [("tight", canny_tight), ("loose", canny_loose), ("auto", canny_auto)]:
    ratio = float(np.count_nonzero(edge)) / edge.size * 100.0
    print(f"[edge] Canny-{name}: edge pixel ratio = {ratio:.2f}%")
print(f"[done] 저장 완료: {grid_path}")

# %% [markdown]
# # 02. 어파인 변환 (Affine Transform: 이동 · 회전 · 전단)
#
# 평행선을 보존하는 2x3 변환 행렬 **어파인 변환**을 이용해 이미지 평행 이동(Translation),
# 중심 회전 및 스케일 조정(Rotation+Scale), 그리고 3점 대응 기반 전단 변환(Shear)을 수행합니다.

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
out_dir = OUTPUT_DIR / "ch02_geometry_roi" / "02_affine_transform"
out_dir.mkdir(parents=True, exist_ok=True)

img = cv2.imread(str(SAMPLES_DIR / "part_lowlight.png"), cv2.IMREAD_COLOR)
if img is None:
    raise FileNotFoundError("part_lowlight.png 이미지를 읽을 수 없습니다.")
h, w = img.shape[:2]

# %%
# 1) 평행 이동 (tx=+60, ty=+35): warpAffine은 float32 2x3 변환 행렬을 사용합니다.
m_translate = np.float32([[1, 0, 60], [0, 1, 35]])
translated = cv2.warpAffine(img, m_translate, (w, h), borderValue=(40, 40, 40))

# 2) 중심 기준 회전(+22도, 양수는 반시계 방향) 및 스케일(0.85)
center = (w / 2.0, h / 2.0)
m_rotate = cv2.getRotationMatrix2D(center, angle=22.0, scale=0.85)
rotated = cv2.warpAffine(img, m_rotate, (w, h), borderValue=(40, 40, 40))

# 3) 3점 대응 기반 전단(Shear) 변환: 평행선은 유지하면서 기울기만 변형합니다.
src_pts = np.float32([[80, 70], [w - 80, 70], [80, h - 70]])
dst_pts = np.float32([[110, 85], [w - 60, 105], [55, h - 65]])
m_shear = cv2.getAffineTransform(src_pts, dst_pts)
sheared = cv2.warpAffine(img, m_shear, (w, h), borderValue=(40, 40, 40))

# %%
print("이동 행렬:\n", np.round(m_translate, 3))
print("회전 행렬:\n", np.round(m_rotate, 3))
print("전단 행렬:\n", np.round(m_shear, 3))

grid_path = save_comparison_grid(
    images=[img, translated, rotated, sheared],
    titles=["Original", "Translation (+60,+35)", "Rotate 22 deg, s=0.85", "3-Point Shear Affine"],
    out_path=out_dir / "comparison_affine.png",
    suptitle="Ch02-02: Affine Transformations (2x3 Matrix)",
    cols=4,
)
print(f"[완료] 어파인 비교 저장: {grid_path}")

# %% [markdown]
# # 03. 원근 변환과 호모그래피 (Perspective Transform & Homography)
#
# 기울어진 설비 계기판 이미지(`tilted_gauge.png`)와 4개의 꼭짓점 좌표(`gauge_corners.json`)를 사용해
# 3x3 호모그래피 행렬을 계산하고, 정면에서 촬영한 듯한 평면 뷰(Bird's-eye / Front-parallel View)로
# 보정합니다.

# %%
from __future__ import annotations

import json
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
out_dir = OUTPUT_DIR / "ch02_geometry_roi" / "03_perspective_homography"
out_dir.mkdir(parents=True, exist_ok=True)

meta = json.loads((SAMPLES_DIR / "gauge_corners.json").read_text(encoding="utf-8"))
img = cv2.imread(str(SAMPLES_DIR / meta["image"]), cv2.IMREAD_COLOR)
if img is None:
    raise FileNotFoundError(f"이미지를 읽을 수 없습니다: {meta['image']}")

src_pts = np.array(meta["corners_tl_tr_br_bl"], dtype=np.float32)

# %%
# 원본 위에 4꼭짓점 다각형 시각화 (polylines는 int32 좌표를 기대합니다)
annotated = img.copy()
cv2.polylines(
    annotated,
    [src_pts.astype(np.int32)],
    isClosed=True,
    color=(0, 220, 120),
    thickness=3,
)
labels = ["TL", "TR", "BR", "BL"]
for pt, label in zip(src_pts, labels):
    px, py = int(pt[0]), int(pt[1])
    cv2.circle(annotated, (px, py), 7, (0, 100, 255), -1)
    cv2.putText(
        annotated, label, (px + 8, py - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2
    )

# 출력 크기 결정 (표준 계기판 종횡비 유지)
out_w, out_h = 360, 260
dst_pts = np.array(
    [[0, 0], [out_w - 1, 0], [out_w - 1, out_h - 1], [0, out_h - 1]],
    dtype=np.float32,
)

# 4점 대응으로 3x3 호모그래피 행렬을 구하고 원근 왜곡을 정면 사각형으로 폅니다.
h_mat = cv2.getPerspectiveTransform(src_pts, dst_pts)
rectified = cv2.warpPerspective(img, h_mat, (out_w, out_h), flags=cv2.INTER_LINEAR)

# %%
print("호모그래피 행렬 H (3x3):\n", np.round(h_mat, 4))
grid_path = save_comparison_grid(
    images=[img, annotated, rectified],
    titles=["Tilted Input", "4 Corners (TL/TR/BR/BL)", f"Rectified ({out_w}x{out_h})"],
    out_path=out_dir / "comparison_perspective.png",
    suptitle="Ch02-03: Perspective Transform & Homography",
    cols=3,
)
print(f"[완료] 원근 보정 비교 저장: {grid_path}")

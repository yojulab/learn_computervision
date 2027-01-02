# %% [markdown]
# # 03. 윤곽선(Contour) 검출 및 바운딩박스 추출
# Canny + Close로 정리한 마스크에서 외부 윤곽선을 검출하고 면적·원형도 기반 필터링 후
# xyxy 바운딩박스와 최소 외접 사각형을 시각화합니다.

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
from shared.viz_utils import draw_labeled_boxes, save_comparison_grid, save_image  # noqa: E402

# %%
samples_dir = ensure_samples()
img_bgr = cv2.imread(str(samples_dir / "part_lowlight.png"))
if img_bgr is None:
    raise FileNotFoundError("part_lowlight.png 로드 실패")

gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
blur = cv2.GaussianBlur(gray, (5, 5), 1.0)
edges = cv2.Canny(blur, 50, 140)
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

# %%
# RETR_EXTERNAL로 최외곽 윤곽선만 추출하고, CHAIN_APPROX_SIMPLE로 꼭짓점을 압축 저장합니다.
contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
img_contours = img_bgr.copy()
cv2.drawContours(img_contours, contours, -1, (0, 220, 255), 2)

min_area = 250.0
max_area = float(gray.shape[0] * gray.shape[1]) * 0.4
boxes: list[list[int]] = []
labels: list[str] = []

for idx, cnt in enumerate(sorted(contours, key=cv2.contourArea, reverse=True)):
    area = cv2.contourArea(cnt)
    if not (min_area <= area <= max_area):
        continue
    x, y, w, h = cv2.boundingRect(cnt)
    # 원형도(Circularity): 4π·면적 / 둘레^2 — 완전한 원일수록 1.0에 가까워집니다.
    perimeter = cv2.arcLength(cnt, True)
    circularity = (4.0 * np.pi * area / (perimeter**2)) if perimeter > 0 else 0.0
    boxes.append([x, y, x + w, y + h])
    labels.append(f"C{idx}:A{int(area)}:R{circularity:.2f}")

img_boxes = draw_labeled_boxes(img_bgr, boxes, labels, thickness=2)

# %%
out_dir = OUTPUT_DIR / "ch04" / "l1_03_contour_bbox"
out_dir.mkdir(parents=True, exist_ok=True)
save_image(img_boxes, out_dir / "contour_boxes.png")
grid_path = save_comparison_grid(
    images=[img_bgr, closed, img_contours, img_boxes],
    titles=["Original", "Canny + Close", "All Contours", f"Filtered BBoxes ({len(boxes)})"],
    out_path=out_dir / "contour_grid.png",
    suptitle="Ch04 L1-03: Contour Detection & Bounding Boxes",
    cols=2,
)

print(f"[contour] total={len(contours)}, filtered={len(boxes)}")
for lbl, box in zip(labels, boxes):
    print(f"  - {lbl} -> xyxy={box}")
print(f"[done] 저장 완료: {grid_path}")

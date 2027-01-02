# %% [markdown]
# # 03. YOLO TXT 정규화 라벨 포맷 이해
# `annotations/yolo/part_01.txt`와 `classes.txt`를 읽어 정규화 중심 좌표 `(cx, cy, w, h)`를
# 픽셀 좌표 `(x1, y1, x2, y2)`로 역변환하고 이미지 위에 오버레이합니다.

# %%
from __future__ import annotations

import sys
from pathlib import Path

import cv2

# 저장소 루트를 찾아 sys.path에 추가해 공통 모듈(shared.*)을 임포트합니다.
_start = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd().resolve()
REPO_ROOT = next((p for p in (_start, *_start.parents) if (p / "shared").is_dir()), _start)
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples  # noqa: E402
from shared.viz_utils import draw_labeled_boxes, save_image  # noqa: E402

# %%
samples_dir = ensure_samples()
yolo_dir = samples_dir / "annotations" / "yolo"
classes = [
    line.strip()
    for line in (yolo_dir / "classes.txt").read_text(encoding="utf-8").splitlines()
    if line.strip()
]

img_path = samples_dir / "batch_parts" / "part_01.png"
img_bgr = cv2.imread(str(img_path))
if img_bgr is None:
    raise FileNotFoundError(f"이미지 로드 실패: {img_path}")
img_h, img_w = img_bgr.shape[:2]

# %%
boxes: list[list[float]] = []
labels: list[str] = []
label_path = yolo_dir / "part_01.txt"

for line in label_path.read_text(encoding="utf-8").splitlines():
    parts = line.strip().split()
    if len(parts) != 5:
        continue
    # YOLO 라벨은 0~1로 정규화된 (cx, cy, w, h)이므로 이미지 너비·높이를 곱해 복원합니다.
    cls_id = int(parts[0])
    cx, cy, bw, bh = [float(v) for v in parts[1:]]
    x1 = (cx - bw / 2.0) * img_w
    y1 = (cy - bh / 2.0) * img_h
    x2 = (cx + bw / 2.0) * img_w
    y2 = (cy + bh / 2.0) * img_h
    cls_name = classes[cls_id] if 0 <= cls_id < len(classes) else f"cls_{cls_id}"
    boxes.append([x1, y1, x2, y2])
    labels.append(f"{cls_id}:{cls_name}")
    print(
        f"[YOLO] {cls_name:10s} norm=({cx:.3f},{cy:.3f},{bw:.3f},{bh:.3f}) "
        f"-> px=({x1:.0f},{y1:.0f},{x2:.0f},{y2:.0f})"
    )

# %%
vis = draw_labeled_boxes(img_bgr, boxes, labels, thickness=2)
out_path = OUTPUT_DIR / "ch05" / "l1_03_yolo" / "yolo_part01_overlay.png"
save_image(vis, out_path)
print(f"[done] 저장 완료: {out_path}")

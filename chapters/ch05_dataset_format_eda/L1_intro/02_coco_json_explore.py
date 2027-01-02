# %% [markdown]
# # 02. COCO JSON 구조 탐색 및 시각화
# `annotations/coco_instances.json`의 `images` / `categories` / `annotations` 관계를
# 딕셔너리 인덱스로 조인하고, `part_01.png`의 xywh 박스를 xyxy로 변환해 시각화합니다.

# %%
from __future__ import annotations

import json
import sys
from collections import Counter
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
coco_path = samples_dir / "annotations" / "coco_instances.json"
coco = json.loads(coco_path.read_text(encoding="utf-8"))

# COCO 포맷은 category_id / image_id 외래 키로 세 테이블을 조인하는 구조입니다.
cat_map = {int(c["id"]): str(c["name"]) for c in coco["categories"]}
img_map = {int(im["id"]): im for im in coco["images"]}

cat_counts = Counter(cat_map.get(int(a["category_id"]), "unknown") for a in coco["annotations"])
print(
    f"[COCO] images={len(img_map)}, categories={len(cat_map)}, "
    f"annotations={len(coco['annotations'])}"
)
for name, cnt in sorted(cat_counts.items()):
    print(f"  - {name:10s}: {cnt}")

# %%
target_img_id = 1
target_info = img_map[target_img_id]
boxes: list[list[float]] = []
labels: list[str] = []

for ann in coco["annotations"]:
    if int(ann["image_id"]) != target_img_id:
        continue
    # COCO의 [x, y, width, height] 픽셀 좌표를 시각화용 [x1, y1, x2, y2]로 변환합니다.
    x, y, bw, bh = [float(v) for v in ann["bbox"]]
    boxes.append([x, y, x + bw, y + bh])
    labels.append(cat_map.get(int(ann["category_id"]), "unknown"))

img_path = samples_dir / "batch_parts" / str(target_info["file_name"])
img_bgr = cv2.imread(str(img_path))
if img_bgr is None:
    raise FileNotFoundError(f"이미지 로드 실패: {img_path}")

vis = draw_labeled_boxes(img_bgr, boxes, labels, thickness=2)
out_path = OUTPUT_DIR / "ch05" / "l1_02_coco" / "coco_part01_overlay.png"
save_image(vis, out_path)
print(f"[done] 저장 완료: {out_path}")

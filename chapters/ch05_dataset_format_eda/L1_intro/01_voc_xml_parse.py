# %% [markdown]
# # 01. Pascal VOC XML 어노테이션 파싱
# `annotations/voc/part_01.xml`에서 이미지 크기와 객체별 xyxy 바운딩박스를 추출하고
# 원본 이미지(`batch_parts/part_01.png`) 위에 시각화합니다.

# %%
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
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
xml_path = samples_dir / "annotations" / "voc" / "part_01.xml"
tree = ET.parse(xml_path)
root = tree.getroot()

filename = root.findtext("filename", default="")
width = int(root.findtext("size/width", default="0"))
height = int(root.findtext("size/height", default="0"))

# Pascal VOC는 <object>/<bndbox> 아래 픽셀 단위 좌상단·우하단(xyxy) 좌표를 저장합니다.
boxes: list[list[int]] = []
labels: list[str] = []
for obj in root.findall("object"):
    name = obj.findtext("name", default="unknown")
    xmin = int(float(obj.findtext("bndbox/xmin", default="0")))
    ymin = int(float(obj.findtext("bndbox/ymin", default="0")))
    xmax = int(float(obj.findtext("bndbox/xmax", default="0")))
    ymax = int(float(obj.findtext("bndbox/ymax", default="0")))
    boxes.append([xmin, ymin, xmax, ymax])
    labels.append(name)

print(f"[VOC] file={filename}, size=({width}x{height}), objects={len(boxes)}")
for lbl, box in zip(labels, boxes):
    print(f"  - {lbl:10s}: xyxy={box}")

# %%
img_path = samples_dir / "batch_parts" / filename
img_bgr = cv2.imread(str(img_path))
if img_bgr is None:
    raise FileNotFoundError(f"이미지 로드 실패: {img_path}")

vis = draw_labeled_boxes(img_bgr, boxes, labels, thickness=2)
out_path = OUTPUT_DIR / "ch05" / "l1_01_voc" / "voc_parsed_overlay.png"
save_image(vis, out_path)
print(f"[done] 저장 완료: {out_path}")

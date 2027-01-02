"""L2 실습: COCO JSON 어노테이션을 YOLO TXT 포맷 + data.yaml로 변환."""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import yaml

# 스크립트 기준 3단계 상위(저장소 루트)를 sys.path에 추가해 shared 모듈을 임포트합니다.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples  # noqa: E402


def convert_coco_to_yolo(
    coco_path: Path,
    out_root: Path,
    clip_to_bounds: bool = True,
) -> dict[str, object]:
    """COCO JSON 파일을 YOLO 라벨 디렉터리 및 data.yaml로 변환합니다."""
    coco = json.loads(coco_path.read_text(encoding="utf-8"))
    labels_dir = out_root / "labels"
    labels_dir.mkdir(parents=True, exist_ok=True)

    # YOLO 클래스 ID는 반드시 0부터 연속된 정수여야 하므로 정렬 후 재매핑합니다.
    categories = sorted(coco["categories"], key=lambda c: int(c["id"]))
    cat_id_to_yolo_idx = {int(c["id"]): idx for idx, c in enumerate(categories)}
    class_names = [str(c["name"]) for c in categories]

    img_map = {int(im["id"]): im for im in coco["images"]}
    anns_by_img: dict[int, list[dict[str, object]]] = defaultdict(list)
    for ann in coco["annotations"]:
        anns_by_img[int(ann["image_id"])].append(ann)

    clipped_count = 0
    written_boxes = 0

    for img_id, img_info in sorted(img_map.items()):
        img_w = float(img_info["width"])
        img_h = float(img_info["height"])
        stem = Path(str(img_info["file_name"])).stem
        lines: list[str] = []

        for ann in anns_by_img.get(img_id, []):
            x, y, bw, bh = [float(v) for v in ann["bbox"]]  # type: ignore[union-attr]
            x1, y1, x2, y2 = x, y, x + bw, y + bh
            if clip_to_bounds:
                cx1 = max(0.0, min(img_w, x1))
                cy1 = max(0.0, min(img_h, y1))
                cx2 = max(0.0, min(img_w, x2))
                cy2 = max(0.0, min(img_h, y2))
                if (cx1, cy1, cx2, cy2) != (x1, y1, x2, y2):
                    clipped_count += 1
                x1, y1, x2, y2 = cx1, cy1, cx2, cy2

            w_box = x2 - x1
            h_box = y2 - y1
            if w_box <= 0.0 or h_box <= 0.0:
                continue

            cx = ((x1 + x2) / 2.0) / img_w
            cy = ((y1 + y2) / 2.0) / img_h
            nw = w_box / img_w
            nh = h_box / img_h
            cls_idx = cat_id_to_yolo_idx[int(ann["category_id"])]  # type: ignore[arg-type]
            lines.append(f"{cls_idx} {cx:.6f} {cy:.6f} {nw:.6f} {nh:.6f}")
            written_boxes += 1

        label_file = labels_dir / f"{stem}.txt"
        label_file.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")

    data_yaml = {
        "path": str(out_root),
        "train": "images/train",
        "val": "images/val",
        "nc": len(class_names),
        "names": {i: name for i, name in enumerate(class_names)},
    }
    yaml_path = out_root / "data.yaml"
    yaml_text = yaml.safe_dump(data_yaml, sort_keys=False, allow_unicode=True)
    yaml_path.write_text(yaml_text, encoding="utf-8")

    return {
        "num_images": len(img_map),
        "num_classes": len(class_names),
        "written_boxes": written_boxes,
        "clipped_boxes": clipped_count,
        "labels_dir": str(labels_dir),
        "data_yaml": str(yaml_path),
    }


def main() -> None:
    samples_dir = ensure_samples()
    coco_path = samples_dir / "annotations" / "coco_instances.json"
    out_root = OUTPUT_DIR / "ch05" / "l2_coco_to_yolo"
    summary = convert_coco_to_yolo(coco_path, out_root)
    print(f"[coco2yolo] {json.dumps(summary, ensure_ascii=False)}")


if __name__ == "__main__":
    main()

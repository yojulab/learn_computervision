"""L2 실습: COCO 데이터셋 품질 진단(EDA) 및 이상 박스 검증기."""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

# 스크립트 기준 3단계 상위(저장소 루트)를 sys.path에 추가해 shared 모듈을 임포트합니다.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples  # noqa: E402


def validate_coco_dataset(
    coco_path: Path,
    tiny_area_threshold: float = 25.0,
) -> dict[str, object]:
    """클래스 불균형, 라벨 누락 이미지, 초소형 박스, 경계 이탈 박스를 진단합니다."""
    coco = json.loads(coco_path.read_text(encoding="utf-8"))
    cat_map = {int(c["id"]): str(c["name"]) for c in coco["categories"]}
    img_map = {int(im["id"]): im for im in coco["images"]}

    class_counts: Counter[str] = Counter()
    anns_per_image: dict[int, int] = defaultdict(int)
    tiny_boxes: list[dict[str, object]] = []
    out_of_bounds: list[dict[str, object]] = []

    for ann in coco["annotations"]:
        ann_id = int(ann["id"])
        img_id = int(ann["image_id"])
        cat_name = cat_map.get(int(ann["category_id"]), "unknown")
        class_counts[cat_name] += 1
        anns_per_image[img_id] += 1

        img_info = img_map.get(img_id)
        if img_info is None:
            continue
        img_w = float(img_info["width"])
        img_h = float(img_info["height"])
        x, y, bw, bh = [float(v) for v in ann["bbox"]]
        area = bw * bh

        # 면적이 임계값 미만인 초소형 박스와 이미지 경계 밖으로 나간 이탈 박스를 탐지합니다.
        if area < tiny_area_threshold or bw <= 0 or bh <= 0:
            tiny_boxes.append(
                {"ann_id": ann_id, "image_id": img_id, "bbox": [x, y, bw, bh], "area": area}
            )
        if x < 0 or y < 0 or (x + bw) > img_w or (y + bh) > img_h:
            out_of_bounds.append(
                {
                    "ann_id": ann_id,
                    "image_id": img_id,
                    "bbox": [x, y, bw, bh],
                    "image_wh": [img_w, img_h],
                }
            )

    # 라벨이 하나도 없는 이미지는 배경 전용 데이터인지 누락 오류인지 반드시 점검해야 합니다.
    missing_label_images = [
        str(info["file_name"])
        for img_id, info in sorted(img_map.items())
        if anns_per_image[img_id] == 0
    ]

    counts = list(class_counts.values())
    imbalance_ratio = round(max(counts) / max(min(counts), 1), 2) if counts else 0.0

    return {
        "total_images": len(img_map),
        "total_annotations": len(coco["annotations"]),
        "class_distribution": dict(sorted(class_counts.items())),
        "imbalance_ratio_max_min": imbalance_ratio,
        "missing_label_images": missing_label_images,
        "tiny_boxes": tiny_boxes,
        "out_of_bounds_boxes": out_of_bounds,
    }


def main() -> None:
    samples_dir = ensure_samples()
    coco_path = samples_dir / "annotations" / "coco_instances.json"
    report = validate_coco_dataset(coco_path)

    out_dir = OUTPUT_DIR / "ch05" / "l2_dataset_eda"
    out_dir.mkdir(parents=True, exist_ok=True)
    report_path = out_dir / "eda_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[EDA] class_distribution = {report['class_distribution']}")
    print(f"[EDA] imbalance_ratio    = {report['imbalance_ratio_max_min']}")
    print(f"[EDA] missing_labels     = {report['missing_label_images']}")
    print(f"[EDA] tiny_boxes         = {len(report['tiny_boxes'])}")  # type: ignore[arg-type]
    oob_count = len(report["out_of_bounds_boxes"])  # type: ignore[arg-type]
    print(f"[EDA] out_of_bounds      = {oob_count}")
    print(f"[done] 리포트 저장: {report_path}")


if __name__ == "__main__":
    main()

"""L2 실습: 바운딩박스 동기화(bbox-synced) Albumentations 증강 파이프라인."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import albumentations as A
import cv2
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples, set_seed  # noqa: E402
from shared.viz_utils import draw_labeled_boxes, save_comparison_grid  # noqa: E402


def build_bbox_pipeline(min_visibility: float = 0.3) -> A.Compose:
    """COCO 포맷 바운딩박스와 동기화되는 증강 파이프라인을 생성합니다."""
    return A.Compose(
        [
            A.HorizontalFlip(p=0.5),
            A.Affine(
                scale=(0.88, 1.12),
                translate_percent=(-0.08, 0.08),
                rotate=(-15, 15),
                p=0.9,
            ),
            A.RandomBrightnessContrast(brightness_limit=0.2, contrast_limit=0.2, p=0.7),
        ],
        bbox_params=A.BboxParams(
            format="coco",
            label_fields=["class_labels"],
            min_visibility=min_visibility,
        ),
    )


def _coco_to_xyxy(bboxes: list[list[float]]) -> list[list[float]]:
    return [[x, y, x + w, y + h] for x, y, w, h in bboxes]


def main() -> None:
    samples_dir = ensure_samples()
    coco = json.loads((samples_dir / "annotations" / "coco_instances.json").read_text(encoding="utf-8"))
    cat_map = {int(c["id"]): str(c["name"]) for c in coco["categories"]}

    img_path = samples_dir / "batch_parts" / "part_01.png"
    img_bgr = cv2.imread(str(img_path))
    if img_bgr is None:
        raise FileNotFoundError(f"이미지 로드 실패: {img_path}")
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

    orig_bboxes: list[list[float]] = []
    orig_labels: list[str] = []
    for ann in coco["annotations"]:
        if int(ann["image_id"]) == 1:
            orig_bboxes.append([float(v) for v in ann["bbox"]])
            orig_labels.append(cat_map.get(int(ann["category_id"]), "unknown"))

    pipeline = build_bbox_pipeline(min_visibility=0.3)
    vis_images: list[np.ndarray] = [
        draw_labeled_boxes(img_bgr, _coco_to_xyxy(orig_bboxes), orig_labels, thickness=2)
    ]
    vis_titles: list[str] = [f"Original ({len(orig_bboxes)} boxes)"]
    summary_rows: list[dict[str, object]] = []

    for idx in range(5):
        seed = 200 + idx
        set_seed(seed)
        if hasattr(pipeline, "set_random_seed"):
            pipeline.set_random_seed(seed)
        res = pipeline(image=img_rgb, bboxes=orig_bboxes, class_labels=orig_labels)
        aug_rgb = res["image"]
        aug_bboxes = [[round(float(v), 2) for v in b] for b in res["bboxes"]]
        aug_labels = [str(lbl) for lbl in res["class_labels"]]
        aug_bgr = cv2.cvtColor(aug_rgb, cv2.COLOR_RGB2BGR)
        vis_images.append(draw_labeled_boxes(aug_bgr, _coco_to_xyxy(aug_bboxes), aug_labels, thickness=2))
        vis_titles.append(f"Seed {seed} ({len(aug_bboxes)} boxes)")
        summary_rows.append(
            {
                "seed": seed,
                "kept_boxes": len(aug_bboxes),
                "dropped_boxes": len(orig_bboxes) - len(aug_bboxes),
                "labels": aug_labels,
            }
        )

    out_dir = OUTPUT_DIR / "ch06" / "l2_bbox_sync"
    out_dir.mkdir(parents=True, exist_ok=True)
    grid_path = save_comparison_grid(
        images=vis_images,
        titles=vis_titles,
        out_path=out_dir / "bbox_sync_grid.png",
        suptitle="Ch06 L2: BBox-Synchronized Augmentation (min_visibility=0.3)",
        cols=3,
    )
    meta_path = out_dir / "bbox_sync_summary.json"
    meta_path.write_text(json.dumps(summary_rows, indent=2), encoding="utf-8")
    print(f"[bbox_sync] 저장 완료: {grid_path}, summary={meta_path}")


if __name__ == "__main__":
    main()

"""L2 실습: 바운딩박스 동기화(bbox-synced) AlbumentationsX 증강 파이프라인."""

from __future__ import annotations

import json
import sys
from pathlib import Path

# AlbumentationsX 패키지도 기존과 동일하게 `import albumentations as A`로 임포트합니다.
import albumentations as A
import cv2
import numpy as np

# 현재 스크립트 기준으로 3단계 상위(저장소 루트)를 sys.path에 추가해 shared 모듈을 찾습니다.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples, set_seed  # noqa: E402
from shared.viz_utils import draw_labeled_boxes, save_comparison_grid  # noqa: E402


def build_bbox_pipeline(min_visibility: float = 0.3) -> A.Compose:
    """COCO 포맷 바운딩박스와 동기화되는 증강 파이프라인을 생성합니다."""
    # AlbumentationsX 2.7.7 API:
    # - brightness_range / contrast_range: 밝기·대비 증강 범위
    # - coord_format="coco": [x, y, width, height] 픽셀 좌표 규격 지정 (구 format 대체)
    # - min_visibility: 화면 밖으로 잘린 후 원본 면적 대비 남은 비율이 미만이면 박스 제거
    return A.Compose(
        [
            A.HorizontalFlip(p=0.5),
            A.Affine(
                scale=(0.88, 1.12),
                translate_percent=(-0.08, 0.08),
                rotate=(-15, 15),
                p=0.9,
            ),
            A.RandomBrightnessContrast(
                brightness_range=(-0.2, 0.2),
                contrast_range=(-0.2, 0.2),
                p=0.7,
            ),
        ],
        bbox_params=A.BboxParams(
            coord_format="coco",
            label_fields=["class_labels"],
            min_visibility=min_visibility,
        ),
    )


def _coco_to_xyxy(bboxes: list[list[float]]) -> list[list[float]]:
    """시각화 함수가 기대하는 [x1, y1, x2, y2] 형식으로 COCO [x, y, w, h]를 변환합니다."""
    return [[x, y, x + w, y + h] for x, y, w, h in bboxes]


def main() -> None:
    # 샘플 데이터 준비 및 COCO JSON 어노테이션 로드
    samples_dir = ensure_samples()
    coco_path = samples_dir / "annotations" / "coco_instances.json"
    coco = json.loads(coco_path.read_text(encoding="utf-8"))
    cat_map = {int(c["id"]): str(c["name"]) for c in coco["categories"]}

    # OpenCV로 (H, W, 3) uint8 BGR 이미지를 읽고 AlbumentationsX 입력용 RGB로 변환합니다.
    img_path = samples_dir / "batch_parts" / "part_01.png"
    img_bgr = cv2.imread(str(img_path))
    if img_bgr is None:
        raise FileNotFoundError(f"이미지 로드 실패: {img_path}")
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

    # image_id == 1에 해당하는 원본 바운딩박스와 클래스 라벨 목록을 추출합니다.
    orig_bboxes: list[list[float]] = []
    orig_labels: list[str] = []
    for ann in coco["annotations"]:
        if int(ann["image_id"]) == 1:
            orig_bboxes.append([float(v) for v in ann["bbox"]])
            orig_labels.append(cat_map.get(int(ann["category_id"]), "unknown"))

    pipeline = build_bbox_pipeline(min_visibility=0.3)
    # 첫 번째 시각화 이미지는 원본 BGR 위에 원본 박스를 그린 결과입니다.
    vis_images: list[np.ndarray] = [
        draw_labeled_boxes(img_bgr, _coco_to_xyxy(orig_bboxes), orig_labels, thickness=2)
    ]
    vis_titles: list[str] = [f"Original ({len(orig_bboxes)} boxes)"]
    summary_rows: list[dict[str, object]] = []

    for idx in range(5):
        # 서로 다른 시드(200~204)로 5가지 증강 변형을 재현 가능하게 생성합니다.
        seed = 200 + idx
        set_seed(seed)
        if hasattr(pipeline, "set_random_seed"):
            pipeline.set_random_seed(seed)
        # AlbumentationsX는 bboxes를 (N, 4) float32 np.ndarray로 요구합니다.
        bbox_arr = (
            np.asarray(orig_bboxes, dtype=np.float32)
            if orig_bboxes
            else np.empty((0, 4), dtype=np.float32)
        )
        # image, bboxes, class_labels를 동시에 넘겨 좌표가 밀리지 않게 동기화 변환합니다.
        res = pipeline(image=img_rgb, bboxes=bbox_arr, class_labels=orig_labels)
        aug_rgb = res["image"]
        aug_bboxes = [[round(float(v), 2) for v in b] for b in res["bboxes"]]
        aug_labels = [str(lbl) for lbl in res["class_labels"]]
        # OpenCV 그리기 함수와 기본 그리드 저장(assume_bgr=True)을 위해 다시 BGR로 변환합니다.
        aug_bgr = cv2.cvtColor(aug_rgb, cv2.COLOR_RGB2BGR)
        vis_images.append(
            draw_labeled_boxes(aug_bgr, _coco_to_xyxy(aug_bboxes), aug_labels, thickness=2)
        )
        vis_titles.append(f"Seed {seed} ({len(aug_bboxes)} boxes)")
        summary_rows.append(
            {
                "seed": seed,
                "kept_boxes": len(aug_bboxes),
                "dropped_boxes": len(orig_bboxes) - len(aug_bboxes),
                "labels": aug_labels,
            }
        )

    # 비교 그리드 PNG와 시드별 박스 생존/제거 요약 JSON을 저장합니다.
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

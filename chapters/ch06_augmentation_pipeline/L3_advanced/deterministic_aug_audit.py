"""L3 심화: 증강 파이프라인 시드 재현성 및 바운딩박스 유효성 감사(Audit) JSON 생성기."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

# AlbumentationsX도 기존과 동일하게 `import albumentations as A`로 임포트합니다.
import albumentations as A
import cv2
import numpy as np

# 저장소 루트를 sys.path에 추가해 공통 모듈(shared.*)을 임포트합니다.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples, set_seed  # noqa: E402


def _apply_seeded(
    pipeline: A.Compose,
    seed: int,
    image: np.ndarray,
    bboxes: list[list[float]],
    class_labels: list[str],
) -> dict[str, object]:
    """전역 시드와 파이프라인 내부 난수 시드를 함께 고정해 증강을 실행합니다."""
    set_seed(seed)
    if hasattr(pipeline, "set_random_seed"):
        pipeline.set_random_seed(seed)
    # AlbumentationsX는 bboxes를 (N, 4) float32 np.ndarray로 요구합니다.
    bbox_arr = (
        np.asarray(bboxes, dtype=np.float32)
        if bboxes
        else np.empty((0, 4), dtype=np.float32)
    )
    return pipeline(image=image, bboxes=bbox_arr, class_labels=class_labels)


def _hash_array(arr: np.ndarray) -> str:
    """이미지 배열 바이트의 SHA-256 해시 앞 16자리를 계산해 픽셀 동일성을 검증합니다."""
    return hashlib.sha256(arr.tobytes()).hexdigest()[:16]


def run_augmentation_audit(seeds: tuple[int, ...] = (42, 77, 123)) -> dict[str, object]:
    """동일 시드 2회 실행의 바이트 동일성과 증강 후 박스 범위 유효성을 감사합니다."""
    samples_dir = ensure_samples()
    # OpenCV로 (H, W, 3) uint8 BGR 이미지를 읽은 뒤 AlbumentationsX용 RGB로 변환합니다.
    img_bgr = cv2.imread(str(samples_dir / "batch_parts" / "part_01.png"))
    if img_bgr is None:
        raise FileNotFoundError("part_01.png 로드 실패")
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    img_h, img_w = img_rgb.shape[:2]

    # COCO JSON에서 image_id == 1인 바운딩박스([x, y, w, h])와 클래스명을 추출합니다.
    coco_path = samples_dir / "annotations" / "coco_instances.json"
    coco = json.loads(coco_path.read_text(encoding="utf-8"))
    cat_map = {int(c["id"]): str(c["name"]) for c in coco["categories"]}
    orig_bboxes = [
        [float(v) for v in a["bbox"]] for a in coco["annotations"] if int(a["image_id"]) == 1
    ]
    orig_labels = [
        cat_map.get(int(a["category_id"]), "unknown")
        for a in coco["annotations"]
        if int(a["image_id"]) == 1
    ]

    # AlbumentationsX 2.7.7 API: brightness_range, contrast_range, coord_format="coco" 사용
    # Compose 생성 시 초기 seed를 지정하고, 실행마다 set_random_seed()로도 고정합니다.
    pipeline = A.Compose(
        [
            A.HorizontalFlip(p=0.5),
            A.Affine(scale=(0.9, 1.1), translate_percent=(-0.06, 0.06), rotate=(-12, 12), p=0.9),
            A.RandomBrightnessContrast(
                brightness_range=(-0.2, 0.2),
                contrast_range=(-0.2, 0.2),
                p=0.8,
            ),
        ],
        bbox_params=A.BboxParams(
            coord_format="coco",
            label_fields=["class_labels"],
            min_visibility=0.3,
        ),
        seed=seeds[0],
    )

    seed_results: list[dict[str, object]] = []
    all_reproducible = True
    all_boxes_valid = True

    for seed in seeds:
        # 동일 시드로 2회 실행해 이미지 해시와 박스 좌표가 완벽히 일치하는지 확인합니다.
        r1 = _apply_seeded(pipeline, seed, img_rgb, orig_bboxes, orig_labels)
        r2 = _apply_seeded(pipeline, seed, img_rgb, orig_bboxes, orig_labels)
        h1 = _hash_array(r1["image"])  # type: ignore[arg-type]
        h2 = _hash_array(r2["image"])  # type: ignore[arg-type]
        b1 = [[round(float(v), 4) for v in b] for b in r1["bboxes"]]  # type: ignore[attr-defined]
        b2 = [[round(float(v), 4) for v in b] for b in r2["bboxes"]]  # type: ignore[attr-defined]
        reproducible = (h1 == h2) and (b1 == b2)

        # 생존 박스가 이미지 경계 [0, img_w] x [0, img_h] 안쪽에 있고 양수 크기인지 검사합니다.
        invalid_boxes = 0
        for x, y, bw, bh in b1:
            if x < -1e-2 or y < -1e-2 or bw <= 0 or bh <= 0 or (x + bw) > img_w + 1e-2:
                invalid_boxes += 1
            elif (y + bh) > img_h + 1e-2:
                invalid_boxes += 1

        all_reproducible = all_reproducible and reproducible
        all_boxes_valid = all_boxes_valid and (invalid_boxes == 0)
        seed_results.append(
            {
                "seed": seed,
                "image_hash_run1": h1,
                "image_hash_run2": h2,
                "reproducible": reproducible,
                "kept_boxes": len(b1),
                "invalid_boxes": invalid_boxes,
            }
        )

    # 최종 감사 리포트: all_reproducible 및 all_boxes_valid가 모두 참이면 PASS
    audit = {
        "albumentations_version": A.__version__,
        "input_image": "batch_parts/part_01.png",
        "image_wh": [img_w, img_h],
        "orig_box_count": len(orig_bboxes),
        "all_reproducible": all_reproducible,
        "all_boxes_valid": all_boxes_valid,
        "status": "PASS" if (all_reproducible and all_boxes_valid) else "FAIL",
        "seeds": seed_results,
    }
    out_dir = OUTPUT_DIR / "ch06" / "l3_aug_audit"
    out_dir.mkdir(parents=True, exist_ok=True)
    audit_path = out_dir / "deterministic_aug_audit.json"
    audit_path.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    return audit


def main() -> None:
    audit = run_augmentation_audit()
    seed_count = len(audit["seeds"])  # type: ignore[arg-type]
    print(f"[aug_audit] status={audit['status']} seeds={seed_count}")


if __name__ == "__main__":
    main()

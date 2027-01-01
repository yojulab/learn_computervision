"""ch06 Step 02: COCO JSON 및 YOLO TXT 라벨 무결성 자동 검증기.

[기능 목적]
현장 데이터셋에는 정규화 범위 초과(`cx > 1.0`), 음수 크기(`w < 0`), 미정의 클래스 ID 등
오염된 어노테이션이 섞여 학습 중 NaN 손실이나 사일런트 버그를 유발합니다.
`data/annotations/coco_instances.json`과 `data/annotations/yolo_labels/*.txt`
(고의 오염 파일 `sample_03_corrupt.txt` 포함)를 자동 스캔하여 모든 결함을 적발합니다.

[핵심 수식/원리]
1. COCO 포맷 무결성 규칙:
   - `category_id` ∈ `categories[].id`
   - `bbox = [x, y, w, h]`: `w > 0`, `h > 0`, `0 <= x`, `0 <= y`, `x + w <= img_w`, `y + h <= img_h`
2. YOLO 정규화 포맷 무결성 규칙 (`class cx cy w h`):
   - `class_id` ∈ `valid_classes` (`{0, 1, 2}`)
   - `0.0 <= cx <= 1.0`, `0.0 <= cy <= 1.0`
   - `0.0 < w <= 1.0`, `0.0 < h <= 1.0`

[01_beginner.py / 02_expert.py 와의 연결점]
- `01_beginner.py`의 기본 YOLO 줄 카운터를 확장하여,
- `02_expert.py`의 `validate_coco_and_yolo()` 검증기를 상세 오류 리포트와 함께 독립 실행합니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image, ImageDraw

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import ensure_lecture_dataset, load_json, load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


def validate_coco_and_yolo(coco: dict, yolo_dir: Path, valid_classes: set[int]) -> dict:
    """COCO JSON과 YOLO TXT 디렉터리를 전수 검사하여 오류 목록과 통계를 반환합니다."""
    # [1단계] COCO 카테고리 ID 및 이미지 해상도 인덱스 구축
    cat_ids = {c["id"] for c in coco["categories"]}
    img_dims = {im["id"]: (im["width"], im["height"]) for im in coco["images"]}
    coco_errors: list[str] = []

    for ann in coco["annotations"]:
        if ann["category_id"] not in cat_ids:
            coco_errors.append(f"ann {ann['id']}: invalid category_id {ann['category_id']}")
        w, h = img_dims[ann["image_id"]]
        bx, by, bw, bh = ann["bbox"]
        if bw <= 0 or bh <= 0 or bx < 0 or by < 0 or bx + bw > w or by + bh > h:
            coco_errors.append(f"ann {ann['id']}: out-of-bounds bbox {ann['bbox']} for {(w, h)}")

    # [2단계] YOLO TXT 파일별 라인 단위 스캔 및 3종 핵심 위반 검사
    yolo_errors: list[str] = []
    yolo_files = sorted(yolo_dir.glob("*.txt"))
    valid_files = 0

    for txt in yolo_files:
        file_ok = True
        for lineno, line in enumerate(txt.read_text(encoding="utf-8").splitlines(), start=1):
            parts = line.strip().split()
            if len(parts) != 5:
                yolo_errors.append(f"{txt.name}:{lineno} bad field count ({len(parts)})")
                file_ok = False
                continue
            cls_id = int(parts[0])
            cx, cy, bw, bh = map(float, parts[1:])
            if cls_id not in valid_classes:
                yolo_errors.append(f"{txt.name}:{lineno} undefined class {cls_id}")
                file_ok = False
            if not (0.0 <= cx <= 1.0 and 0.0 <= cy <= 1.0):
                yolo_errors.append(f"{txt.name}:{lineno} center out of [0,1]: ({cx}, {cy})")
                file_ok = False
            if not (0.0 < bw <= 1.0 and 0.0 < bh <= 1.0):
                yolo_errors.append(f"{txt.name}:{lineno} invalid size: ({bw}, {bh})")
                file_ok = False
        if file_ok:
            valid_files += 1

    return {
        "coco_annotations_checked": len(coco["annotations"]),
        "coco_error_count": len(coco_errors),
        "coco_errors": coco_errors,
        "yolo_total_files": len(yolo_files),
        "yolo_valid_files": valid_files,
        "yolo_corrupt_files": len(yolo_files) - valid_files,
        "yolo_error_count": len(yolo_errors),
        "yolo_errors": yolo_errors,
    }


def run_step() -> dict:
    """실제 COCO JSON 및 YOLO TXT 데이터셋 무결성 검사 실행."""
    seed_everything(42)
    ensure_lecture_dataset()

    with measure_latency() as timer:
        # [1단계] COCO JSON 및 YOLO 디렉터리 경로 로드
        coco = load_json("data/annotations/coco_instances.json")
        yolo_dir = _REPO_ROOT / "data/annotations/yolo_labels"

        # [2단계] 전수 검증 수행 (유효 클래스: 0, 1, 2)
        report = validate_coco_and_yolo(coco, yolo_dir, valid_classes={0, 1, 2})

    # [3단계] COCO/YOLO 정상 vs 오염 박스 도식 및 검증 통계 다중 패널 시각화 저장
    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    h, w = pcb.shape[:2]
    yolo_vis_pil = Image.fromarray(pcb.copy())
    draw = ImageDraw.Draw(yolo_vis_pil)
    for txt in sorted(yolo_dir.glob("*.txt")):
        is_corrupt = "corrupt" in txt.name
        color = (255, 64, 64) if is_corrupt else (0, 255, 128)
        for line in txt.read_text(encoding="utf-8").splitlines():
            parts = line.strip().split()
            if len(parts) != 5:
                continue
            _, cx, cy, bw, bh = map(float, parts)
            x1 = int(round((cx - abs(bw) * 0.5) * w))
            y1 = int(round((cy - abs(bh) * 0.5) * h))
            x2 = int(round((cx + abs(bw) * 0.5) * w))
            y2 = int(round((cy + abs(bh) * 0.5) * h))
            draw.rectangle([x1, y1, x2, y2], outline=color, width=2)
    yolo_box_vis = np.asarray(yolo_vis_pil, dtype=np.uint8)

    out_path = plot_and_show_panels(
        [
            {"title": "1. YOLO Boxes (Green=OK, Red=Corrupt)", "image": yolo_box_vis},
            {
                "title": "2. Annotation Audit Counts",
                "x": ["COCO Checked", "COCO Err", "YOLO Files", "YOLO Err"],
                "y": [
                    report["coco_annotations_checked"],
                    report["coco_error_count"],
                    report["yolo_total_files"],
                    report["yolo_error_count"],
                ],
                "kind": "bar",
            },
            {
                "title": "3. YOLO File Integrity",
                "x": ["Valid Files", "Corrupt Files"],
                "y": [report["yolo_valid_files"], report["yolo_corrupt_files"]],
                "kind": "bar",
            },
        ],
        out_name="ch09_step02_label_validator.png",
        suptitle="ch09 Step 02: COCO JSON & YOLO TXT Label Integrity Validator",
    )

    return {
        "step": "step02",
        "feature": "coco_yolo_label_validator",
        **report,
        "latency_ms": round(timer.elapsed_ms, 3),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch06 Step 02: COCO/YOLO Label Validator", run_step())

"""L2 실습: Contour 기반 결함 후보 ROI 자동 크롭 및 JSON 메타데이터 저장."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

# 스크립트 기준 3단계 상위(저장소 루트)를 sys.path에 추가해 shared 모듈을 임포트합니다.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples  # noqa: E402
from shared.viz_utils import draw_labeled_boxes, save_comparison_grid, save_image  # noqa: E402


def extract_defect_rois(
    img_bgr: np.ndarray,
    min_area: float = 120.0,
    max_area_ratio: float = 0.25,
    pad: int = 8,
) -> tuple[list[dict[str, object]], np.ndarray]:
    """어두운 표면 결함 후보 영역을 윤곽선으로 검출하고 ROI 메타데이터를 반환합니다."""
    h, w = img_bgr.shape[:2]
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)

    # 배경 대비 어두운 결함을 강조하기 위한 Blackhat 모폴로지(닫기 결과 - 원본)
    bh_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
    blackhat = cv2.morphologyEx(enhanced, cv2.MORPH_BLACKHAT, bh_kernel)
    _, thresh = cv2.threshold(blackhat, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # 닫기로 끊어진 결함 조각을 잇고, 열기로 3x3 미만의 미세 잡음을 제거합니다.
    close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, close_kernel)
    open_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, open_kernel)

    contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    max_area = float(h * w) * max_area_ratio

    records: list[dict[str, object]] = []
    for cnt in sorted(contours, key=cv2.contourArea, reverse=True):
        area = float(cv2.contourArea(cnt))
        if not (min_area <= area <= max_area):
            continue
        x, y, bw, bh = cv2.boundingRect(cnt)
        x1 = max(0, x - pad)
        y1 = max(0, y - pad)
        x2 = min(w, x + bw + pad)
        y2 = min(h, y + bh + pad)
        aspect = round(bw / max(bh, 1), 3)
        roi_id = len(records) + 1
        records.append(
            {
                "roi_id": f"defect_{roi_id:02d}",
                "xyxy": [x1, y1, x2, y2],
                "area_px": round(area, 1),
                "aspect_ratio": aspect,
                "size_hw": [y2 - y1, x2 - x1],
            }
        )
    return records, cleaned


def main() -> None:
    samples_dir = ensure_samples()
    img_path = samples_dir / "part_lowlight.png"
    img_bgr = cv2.imread(str(img_path))
    if img_bgr is None:
        raise FileNotFoundError(f"이미지 로드 실패: {img_path}")

    out_dir = OUTPUT_DIR / "ch04" / "l2_defect_rois"
    crop_dir = out_dir / "crops"
    crop_dir.mkdir(parents=True, exist_ok=True)

    records, mask = extract_defect_rois(img_bgr)
    boxes: list[list[int]] = []
    labels: list[str] = []
    crop_images: list[np.ndarray] = []

    for rec in records:
        x1, y1, x2, y2 = rec["xyxy"]  # type: ignore[misc]
        crop = img_bgr[y1:y2, x1:x2]
        crop_path = crop_dir / f"{rec['roi_id']}.png"
        save_image(crop, crop_path)
        rec["crop_file"] = str(crop_path.relative_to(OUTPUT_DIR))
        boxes.append([x1, y1, x2, y2])
        labels.append(str(rec["roi_id"]))
        crop_images.append(crop)

    annotated = draw_labeled_boxes(img_bgr, boxes, labels, thickness=2)
    save_image(annotated, out_dir / "annotated_defects.png")
    save_image(mask, out_dir / "defect_mask.png")

    meta = {
        "source_image": img_path.name,
        "image_shape_hw": list(img_bgr.shape[:2]),
        "num_rois": len(records),
        "rois": records,
    }
    json_path = out_dir / "defect_rois.json"
    json_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")

    preview_images = [img_bgr, mask, annotated, *crop_images[:3]]
    preview_titles = ["Original", "Blackhat Mask", f"Detected ({len(records)})", *labels[:3]]
    save_comparison_grid(
        images=preview_images,
        titles=preview_titles,
        out_path=out_dir / "defect_roi_grid.png",
        suptitle="Ch04 L2: Contour-based Defect ROI Extractor",
        cols=3,
    )
    print(f"[defect_roi] 검출={len(records)}건, JSON={json_path}")


if __name__ == "__main__":
    main()

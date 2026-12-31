"""ch03 Step 02: LabelImg Pascal VOC XML 파싱, 경계 안전 클리핑 및 객체별 ROI 패치 추출.

기능 목적:
    1. LabelImg 표준 포맷인 Pascal VOC XML(`data/annotations/voc_sample.xml`)에서
       각 객체의 클래스명(`name`)과 바운딩박스 좌표(`xmin, ymin, xmax, ymax`)를 파싱합니다.
    2. 이미지 해상도 `(W, H)`를 벗어나는 잘못된 라벨 좌표(음수 또는 `>= W, H`)가 입력되더라도
       슬라이싱 오류나 빈 패치가 생기지 않도록 경계 안전 클리핑(Boundary-safe Clipping)을 적용합니다.
    3. 검증된 좌표로 객체별 ROI 패치를 잘라내 패치 크기, 면적, 평균 밝기를 확인합니다.

핵심 수식/원리:
    - 경계 안전 클리핑:
      x_1 = clip(xmin, 0, W - 1),   y_1 = clip(ymin, 0, H - 1)
      x_2 = clip(xmax, x_1 + 1, W), y_2 = clip(ymax, y_1 + 1, H)
      → 최소 폭·높이 1픽셀 이상이 항상 보장되어 다운스트림 분류기/특징 추출기 입력 크래시를 방지합니다.

기존 코드와의 연결점:
    - `01_beginner.py`의 `parse_voc_xml()`과 `02_expert.py`의 `parse_voc_and_crop_rois()` 로직을
      경계 초과 클리핑 검증 테스트까지 포함해 독립 모듈로 분리했습니다.
"""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image, ImageDraw

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import ensure_lecture_dataset, load_rgb_image
from shared.env_config import print_report, seed_everything


def clip_bbox_xyxy(raw_box: tuple[int, int, int, int], img_hw: tuple[int, int]) -> list[int]:
    """원시 바운딩박스 (x1, y1, x2, y2)를 이미지 경계 (H, W) 안쪽으로 안전하게 클리핑합니다."""
    h, w = img_hw
    rx1, ry1, rx2, ry2 = raw_box
    x1 = int(np.clip(rx1, 0, w - 1))
    y1 = int(np.clip(ry1, 0, h - 1))
    x2 = int(np.clip(rx2, x1 + 1, w))
    y2 = int(np.clip(ry2, y1 + 1, h))
    return [x1, y1, x2, y2]


def parse_voc_and_crop_rois(xml_path: Path, img: np.ndarray) -> list[dict]:
    """Pascal VOC XML 파일을 파싱하고 경계 클리핑 후 객체별 ROI 패치를 추출합니다."""
    h, w = img.shape[:2]
    root = ET.parse(xml_path).getroot()
    rois: list[dict] = []
    for obj in root.findall("object"):
        name = obj.findtext("name", default="unknown")
        box = obj.find("bndbox")
        if box is None:
            continue
        raw_box = (
            int(box.findtext("xmin", "0")),
            int(box.findtext("ymin", "0")),
            int(box.findtext("xmax", "0")),
            int(box.findtext("ymax", "0")),
        )
        x1, y1, x2, y2 = clip_bbox_xyxy(raw_box, (h, w))
        patch = img[y1:y2, x1:x2]
        rois.append(
            {
                "name": name,
                "bbox_xyxy": [x1, y1, x2, y2],
                "patch": patch,
                "patch_shape": list(patch.shape),
                "area": int((x2 - x1) * (y2 - y1)),
                "mean_intensity": round(float(patch.mean()), 2),
            }
        )
    return rois


def run_step() -> dict:
    """ch03 Step 02 독립 실습을 실행하고 VOC XML ROI 추출 및 클리핑 검증 결과를 반환합니다."""
    seed_everything(42)
    ensure_lecture_dataset()

    # [1단계] PCB 영상 및 LabelImg Pascal VOC XML 로드
    rgb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    xml_path = _REPO_ROOT / "data/annotations/voc_sample.xml"
    rois = parse_voc_and_crop_rois(xml_path, rgb)

    # [2단계] 경계 초과 음수/초과 좌표에 대한 안전 클리핑 동작 검증
    h, w = rgb.shape[:2]
    out_of_bounds_clipped = clip_bbox_xyxy((-12, -8, w + 40, h + 30), (h, w))

    # [3단계] 클래스별 집계 및 JSON 직렬화 가능한 ROI 요약 생성
    class_counts = dict(sorted(Counter(r["name"] for r in rois).items()))
    roi_summaries = [
        {
            "name": r["name"],
            "bbox_xyxy": r["bbox_xyxy"],
            "patch_shape": r["patch_shape"],
            "area": r["area"],
            "mean_intensity": r["mean_intensity"],
        }
        for r in rois
    ]

    # [4단계] VOC 박스 오버레이·추출 ROI 패치·클래스/면적 차트 패널 시각화 저장
    annot_pil = Image.fromarray(rgb.copy())
    draw = ImageDraw.Draw(annot_pil)
    for r in rois:
        x1, y1, x2, y2 = r["bbox_xyxy"]
        draw.rectangle([x1, y1, x2, y2], outline=(0, 255, 128), width=2)
    annotated_rgb = np.asarray(annot_pil, dtype=np.uint8)

    panels: list[dict] = [{"title": f"1. VOC BBoxes ({len(rois)} objs)", "image": annotated_rgb}]
    for idx, r in enumerate(rois[:3], start=2):
        panels.append({"title": f"{idx}. ROI #{idx-1}: {r['name']}", "image": r["patch"]})
    panels.append(
        {
            "title": "5. VOC Class Counts",
            "x": list(class_counts.keys()),
            "y": list(class_counts.values()),
            "kind": "bar",
        }
    )
    panels.append(
        {
            "title": "6. ROI Patch Areas (px^2)",
            "x": [f"#{i+1}:{r['name'][:5]}" for i, r in enumerate(rois)],
            "y": [r["area"] for r in rois],
            "kind": "bar",
        }
    )
    out_path = plot_and_show_panels(
        panels,
        out_name="ch06_step02_voc_xml_roi.png",
        suptitle="ch06 Step 02: LabelImg Pascal VOC XML Parsing & ROI Crops",
    )

    return {
        "step": "step02_pascal_voc_xml_roi_crop",
        "feature": "LabelImg Pascal VOC XML parsing, boundary-safe clipping & ROI patch extraction",
        "source_image": "data/raw_8bit/pcb_uneven_light.png",
        "source_xml": "data/annotations/voc_sample.xml",
        "voc_object_count": len(rois),
        "class_counts": class_counts,
        "clipped_oob_box_example": out_of_bounds_clipped,
        "roi_patches": roi_summaries,
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch03 Step 02: Pascal VOC XML & ROI Crop", run_step())

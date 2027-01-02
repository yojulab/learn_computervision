"""이미지 전처리 & 컴퓨터 비전 기초 (learn_cv_preprocessing) 테스트용 합성 데이터 자동 생성기.

생성 자산 (`data/samples/`):
1. part_lowlight.png            : 불균일 조명·조명 반사·결함/색상 부품이 포함된 제조 이미지
2. batch_parts/part_01..04.png  : 배치 변환/증강용 부품 이미지 4장
3. tilted_gauge.png             : 원근 왜곡된 설비 계기판/문서 이미지
4. gauge_corners.json           : 계기판 4꼭짓점 좌표 (TL, TR, BR, BL)
5. roi_targets.json             : ROI 일괄 크롭(Letterbox 포함) 좌표 목록
6. conveyor_3s.mp4              : 3초(15fps, 45프레임) 합성 컨베이어 벨트 동영상
7. annotations/voc/part_01.xml  : Pascal VOC XML 어노테이션
8. annotations/coco_instances.json : COCO JSON (클래스 불균형·초소형·범위이탈 박스 포함)
9. annotations/yolo/part_01.txt & classes.txt : YOLO 정규화 라벨
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import cv2
import numpy as np

SAMPLES_DIR = Path(__file__).resolve().parent / "samples"


def _make_part_image(
    seed: int = 42, size: tuple[int, int] = (480, 640), lowlight: bool = True
) -> np.ndarray:
    """스마트 제조 부품 외관 + 색상 마커 + 표면 결함을 합성합니다."""
    # 시드 고정 난수 생성기로 항상 동일한 질감의 합성 이미지를 만듭니다.
    rng = np.random.default_rng(seed)
    h, w = size
    # 브러시드 메탈 배경: (H, W, 3) float32로 연산해 오버플로를 방지합니다.
    base = np.full((h, w, 3), 135, dtype=np.float32)
    noise = rng.normal(0, 6.0, (h, w, 1)).astype(np.float32)
    base += noise

    # 불균일 조명 그라디언트 + 스페큘러 반사(가우시안 하이라이트)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if lowlight:
        illum = 0.42 + 0.52 * (xx / w) * (1.0 - 0.35 * (yy / h))
        glare = 95.0 * np.exp(
            -(((xx - w * 0.72) ** 2) + ((yy - h * 0.28) ** 2)) / (2.0 * (75.0**2))
        )
        # 최종 저장용 이미지 규격인 [0, 255] uint8로 클리핑 및 형변환합니다.
        img = np.clip(base * illum[:, :, None] + glare[:, :, None], 0, 255).astype(np.uint8)
    else:
        img = np.clip(base, 0, 255).astype(np.uint8)

    # 메인 부품 플레이트
    cv2.rectangle(img, (80, 70), (w - 80, h - 70), (165, 168, 172), -1)
    cv2.rectangle(img, (80, 70), (w - 80, h - 70), (95, 98, 102), 3)

    # 색상 부품(HSV 마스킹 대상: 빨강/초록/파랑/노랑)
    cv2.circle(img, (180, 175), 34, (35, 35, 225), -1)  # Red cap (BGR)
    cv2.circle(img, (320, 175), 30, (40, 195, 45), -1)  # Green LED
    cv2.rectangle(img, (410, 145), (495, 210), (225, 120, 30), -1)  # Blue block
    cv2.rectangle(img, (165, 285), (275, 350), (30, 220, 240), -1)  # Yellow tag

    # 표면 결함 (스크래치 + 덴트 + 얼룩)
    cv2.line(img, (330, 265), (455, 330), (35, 35, 40), 4)
    cv2.circle(img, (395, 355), 14, (45, 45, 50), -1)
    cv2.ellipse(img, (490, 320), (22, 12), 25, 0, 360, (60, 62, 65), -1)

    return img


def _make_tilted_gauge(size: tuple[int, int] = (480, 640)) -> tuple[np.ndarray, list[list[int]]]:
    """기울어진 설비 계기판/문서 이미지와 4꼭짓점 좌표를 생성합니다."""
    h, w = size
    doc_w, doc_h = 360, 260
    doc = np.full((doc_h, doc_w, 3), 245, dtype=np.uint8)
    cv2.rectangle(doc, (12, 12), (doc_w - 12, doc_h - 12), (30, 30, 30), 3)
    cv2.putText(doc, "PRESSURE GAUGE", (45, 48), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (20, 40, 160), 2)
    cv2.circle(doc, (130, 155), 68, (60, 60, 60), 3)
    cv2.circle(doc, (130, 155), 6, (20, 20, 20), -1)
    cv2.line(doc, (130, 155), (178, 122), (20, 20, 220), 4)
    cv2.rectangle(doc, (225, 95), (330, 215), (225, 235, 245), -1)
    cv2.rectangle(doc, (225, 95), (330, 215), (60, 80, 100), 2)
    cv2.putText(doc, "OK: 4.2", (236, 138), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (20, 120, 20), 2)
    cv2.putText(doc, "BAR", (255, 175), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (40, 40, 40), 2)

    # 정면 계기판의 4꼭짓점(src)을 기울어진 사다리꼴 좌표(dst)로 투영하는 호모그래피 계산
    src = np.array(
        [[0, 0], [doc_w - 1, 0], [doc_w - 1, doc_h - 1], [0, doc_h - 1]],
        dtype=np.float32,
    )
    dst = np.array([[135, 85], [515, 120], [560, 395], [95, 365]], dtype=np.float32)
    mat = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(doc, mat, (w, h), borderValue=(48, 52, 58))
    return warped, dst.astype(int).tolist()


def _make_conveyor_video(out_path: Path, fps: int = 15, seconds: int = 3) -> None:
    """3초짜리 합성 컨베이어 벨트 동영상(MP4)을 생성합니다."""
    # mp4v 코덱으로 (320, 240) 해상도, 초당 fps 프레임짜리 동영상을 기록합니다.
    w, h = 320, 240
    total_frames = fps * seconds
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(out_path), fourcc, fps, (w, h))
    if not writer.isOpened():
        raise RuntimeError(f"VideoWriter 열기 실패: {out_path}")

    try:
        for idx in range(total_frames):
            frame = np.full((h, w, 3), 52, dtype=np.uint8)
            # 컨베이어 레일
            cv2.rectangle(frame, (0, 60), (w, 180), (88, 92, 98), -1)
            cv2.line(frame, (0, 60), (w, 60), (200, 200, 200), 2)
            cv2.line(frame, (0, 180), (w, 180), (200, 200, 200), 2)
            # 벨트 눈금 이동
            offset = (idx * 8) % 40
            for x in range(-40, w + 40, 40):
                cv2.line(frame, (x + offset, 60), (x + offset, 180), (72, 76, 82), 1)
            # 이동 부품 2개
            x1 = int((idx * 6) % (w - 48))
            x2 = int(((idx * 4) + 150) % (w - 44))
            cv2.rectangle(frame, (x1, 90), (x1 + 42, 145), (30, 180, 240), -1)
            cv2.circle(frame, (x2 + 20, 120), 20, (50, 60, 225), -1)
            cv2.putText(
                frame,
                f"F:{idx:02d}",
                (10, 28),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (235, 235, 235),
                2,
            )
            writer.write(frame)
    finally:
        writer.release()


def _write_annotations(ann_dir: Path) -> None:
    """Pascal VOC XML, COCO JSON, YOLO TXT 샘플 어노테이션을 생성합니다."""
    voc_dir = ann_dir / "voc"
    yolo_dir = ann_dir / "yolo"
    voc_dir.mkdir(parents=True, exist_ok=True)
    yolo_dir.mkdir(parents=True, exist_ok=True)

    objects = [
        {"name": "red_cap", "cat_id": 1, "bbox_xywh": [146, 141, 68, 68]},
        {"name": "green_led", "cat_id": 2, "bbox_xywh": [290, 145, 60, 60]},
        {"name": "scratch", "cat_id": 3, "bbox_xywh": [326, 260, 134, 74]},
        {"name": "dent", "cat_id": 4, "bbox_xywh": [380, 340, 30, 30]},
    ]
    img_w, img_h = 640, 480

    # 1) Pascal VOC XML
    root = ET.Element("annotation")
    ET.SubElement(root, "filename").text = "part_01.png"
    size_el = ET.SubElement(root, "size")
    ET.SubElement(size_el, "width").text = str(img_w)
    ET.SubElement(size_el, "height").text = str(img_h)
    ET.SubElement(size_el, "depth").text = "3"
    for obj in objects:
        x, y, bw, bh = obj["bbox_xywh"]
        o_el = ET.SubElement(root, "object")
        ET.SubElement(o_el, "name").text = obj["name"]
        b_el = ET.SubElement(o_el, "bndbox")
        ET.SubElement(b_el, "xmin").text = str(x)
        ET.SubElement(b_el, "ymin").text = str(y)
        ET.SubElement(b_el, "xmax").text = str(x + bw)
        ET.SubElement(b_el, "ymax").text = str(y + bh)
    ET.ElementTree(root).write(voc_dir / "part_01.xml", encoding="utf-8", xml_declaration=True)

    # 2) COCO JSON (클래스 불균형 + 초소형/범위 이탈 진단용 박스 포함)
    categories = [
        {"id": 1, "name": "red_cap"},
        {"id": 2, "name": "green_led"},
        {"id": 3, "name": "scratch"},
        {"id": 4, "name": "dent"},
    ]
    images = [
        {"id": 1, "file_name": "part_01.png", "width": img_w, "height": img_h},
        {"id": 2, "file_name": "part_02.png", "width": img_w, "height": img_h},
        {"id": 3, "file_name": "part_03.png", "width": img_w, "height": img_h},
        {"id": 4, "file_name": "part_04.png", "width": img_w, "height": img_h},
    ]
    annotations = []
    ann_id = 1
    for img_id in (1, 2):
        for obj in objects:
            x, y, bw, bh = obj["bbox_xywh"]
            annotations.append(
                {
                    "id": ann_id,
                    "image_id": img_id,
                    "category_id": obj["cat_id"],
                    "bbox": [x, y, bw, bh],
                    "area": bw * bh,
                    "iscrowd": 0,
                }
            )
            ann_id += 1
    # 진단 테스트용 엣지 케이스 (초소형 박스, 범위 이탈 박스, img 4 누락 라벨)
    annotations.append(
        {
            "id": ann_id,
            "image_id": 3,
            "category_id": 1,
            "bbox": [100, 100, 3, 3],
            "area": 9,
            "iscrowd": 0,
        }
    )
    ann_id += 1
    annotations.append(
        {
            "id": ann_id,
            "image_id": 3,
            "category_id": 1,
            "bbox": [620, 460, 50, 40],
            "area": 2000,
            "iscrowd": 0,
        }
    )
    coco = {"images": images, "annotations": annotations, "categories": categories}
    (ann_dir / "coco_instances.json").write_text(json.dumps(coco, indent=2), encoding="utf-8")

    # 3) YOLO TXT + classes.txt
    classes = [c["name"] for c in categories]
    (yolo_dir / "classes.txt").write_text("\n".join(classes) + "\n", encoding="utf-8")
    lines = []
    for obj in objects:
        x, y, bw, bh = obj["bbox_xywh"]
        cx = (x + bw / 2.0) / img_w
        cy = (y + bh / 2.0) / img_h
        nw = bw / img_w
        nh = bh / img_h
        lines.append(f"{obj['cat_id'] - 1} {cx:.6f} {cy:.6f} {nw:.6f} {nh:.6f}")
    (yolo_dir / "part_01.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def generate_samples() -> Path:
    """모든 합성 샘플 데이터를 data/samples/ 아래에 생성합니다."""
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    batch_dir = SAMPLES_DIR / "batch_parts"
    batch_dir.mkdir(parents=True, exist_ok=True)

    part = _make_part_image(seed=42, lowlight=True)
    cv2.imwrite(str(SAMPLES_DIR / "part_lowlight.png"), part)

    for i in range(1, 5):
        img_i = _make_part_image(seed=40 + i, lowlight=(i % 2 == 1))
        cv2.imwrite(str(batch_dir / f"part_{i:02d}.png"), img_i)

    gauge, corners = _make_tilted_gauge()
    cv2.imwrite(str(SAMPLES_DIR / "tilted_gauge.png"), gauge)
    (SAMPLES_DIR / "gauge_corners.json").write_text(
        json.dumps({"image": "tilted_gauge.png", "corners_tl_tr_br_bl": corners}, indent=2),
        encoding="utf-8",
    )

    roi_targets = {
        "image": "part_lowlight.png",
        "rois": [
            {"name": "red_cap", "xyxy": [140, 135, 220, 215]},
            {"name": "green_led", "xyxy": [285, 140, 355, 210]},
            {"name": "blue_block", "xyxy": [405, 140, 500, 215]},
            {"name": "scratch_area", "xyxy": [320, 255, 465, 340]},
        ],
    }
    roi_json = json.dumps(roi_targets, indent=2)
    (SAMPLES_DIR / "roi_targets.json").write_text(roi_json, encoding="utf-8")

    _make_conveyor_video(SAMPLES_DIR / "conveyor_3s.mp4", fps=15, seconds=3)
    _write_annotations(SAMPLES_DIR / "annotations")
    return SAMPLES_DIR


def main() -> None:
    out = generate_samples()
    print(f"[generate_samples] 완료: {out}")


if __name__ == "__main__":
    main()

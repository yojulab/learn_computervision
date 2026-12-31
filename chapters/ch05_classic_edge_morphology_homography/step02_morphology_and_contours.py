"""ch02 Step 02: 모폴로지 정제(침식·팽창·열기·닫기) 및 연결 컴포넌트 Contour 특징 추출.

기능 목적:
    1. 결함 플레이트 이진 마스크(`gray > 120.0`)에 3×3 구조 요소를 적용해
       침식(Erosion), 팽창(Dilation), 열기(Opening: 외부 점 잡음 제거), 닫기(Closing: 내부 핀홀 메움)를
       수행하고 전경 픽셀 수 변화를 확인합니다.
    2. 정제된 마스크에서 연결 컴포넌트(Connected Component)를 분리해 각 객체의
       면적(Area), 둘레(Perimeter), 바운딩박스(bbox_xyxy), 원형도(Circularity)를 추출합니다.

핵심 수식/원리:
    - 열기(Opening): A ∘ B = (A ⊖ B) ⊕ B  → 침식 후 팽창으로 배경의 고립된 밝은 잡점(Speck) 제거
    - 닫기(Closing): A • B = (A ⊕ B) ⊖ B  → 팽창 후 침식으로 객체 내부의 작은 구멍(Pinhole) 메움
    - 원형도(Circularity): C = 4π · Area / Perimeter^2 (완전한 원에 가까울수록 1.0에 근접)

기존 코드와의 연결점:
    - `01_beginner.py`의 `binary_opening`/`binary_closing` + `label()` 기초 흐름과
      `02_expert.py`의 `extract_contour_features()` 특징 추출기를 독립 모듈로 분리했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import (
    binary_closing,
    binary_dilation,
    binary_erosion,
    binary_opening,
    label,
)

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def extract_contour_features(mask: np.ndarray, min_area: int = 20) -> list[dict]:
    """연결 컴포넌트별로 면적, 둘레, 바운딩박스, 원형도를 계산해 면적 내림차순으로 반환합니다."""
    labeled, n = label(mask)
    items: list[dict] = []
    for cid in range(1, n + 1):
        comp = labeled == cid
        area = int(comp.sum())
        if area < min_area:
            continue
        ys, xs = np.where(comp)
        boundary = comp & ~binary_erosion(comp, structure=np.ones((3, 3)))
        perim = float(max(int(boundary.sum()), 1))
        circ = float(4.0 * np.pi * area / (perim * perim))
        items.append(
            {
                "id": cid,
                "area": area,
                "perimeter": round(perim, 2),
                "bbox_xyxy": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                "circularity": round(min(circ, 1.0), 4),
            }
        )
    return sorted(items, key=lambda d: d["area"], reverse=True)


def run_step() -> dict:
    """ch02 Step 02 독립 실습을 실행하고 모폴로지·윤곽선 통계를 반환합니다."""
    seed_everything(42)

    # [1단계] 이진 전경 마스크 생성 (배경 잡점 및 내부 핀홀 포함)
    plate = load_rgb_image("data/raw_8bit/defect_plate.png")
    gray = plate.mean(axis=2).astype(np.float32)
    raw_bin = gray > 120.0
    st = np.ones((3, 3), dtype=bool)

    # [2단계] 4종 기본/복합 모폴로지 연산 수행
    eroded = binary_erosion(raw_bin, structure=st)
    dilated = binary_dilation(raw_bin, structure=st)
    opened = binary_opening(raw_bin, structure=st)  # 외부 점 잡음 제거
    closed = binary_closing(opened, structure=st)   # 내부 핀홀 메움

    # [3단계] 정제 전/후 연결 컴포넌트 수 및 Contour 특징(면적·둘레·원형도·바운딩박스) 비교
    _, raw_components = label(raw_bin)
    _, opened_components = label(opened)
    contours = extract_contour_features(closed, min_area=20)

    # [4단계] 추출된 Contour 바운딩박스를 원본 위에 오버레이하고 모폴로지 다중 패널 저장
    bbox_canvas = Image.fromarray(plate.copy())
    draw = ImageDraw.Draw(bbox_canvas)
    for c in contours:
        x1, y1, x2, y2 = c["bbox_xyxy"]
        draw.rectangle([x1, y1, x2, y2], outline=(0, 255, 128), width=2)
    bbox_overlay = np.asarray(bbox_canvas, dtype=np.uint8)

    out_path = plot_and_show_panels(
        [
            {"title": "1. Raw Binary (>120)", "image": raw_bin, "cmap": "gray"},
            {"title": "2. Eroded (3x3)", "image": eroded, "cmap": "gray"},
            {"title": "3. Opened (Noise Removed)", "image": opened, "cmap": "gray"},
            {"title": "4. Closed after Open", "image": closed, "cmap": "gray"},
            {"title": f"5. Contour BBoxes ({len(contours)})", "image": bbox_overlay},
            {
                "title": "6. Morph FG Pixel Counts",
                "x": ["Raw", "Erode", "Dilate", "Open", "Close"],
                "y": [int(raw_bin.sum()), int(eroded.sum()), int(dilated.sum()), int(opened.sum()), int(closed.sum())],
                "kind": "bar",
            },
        ],
        out_name="ch05_step02_morphology_contours.png",
        suptitle="ch05 Step 02: Morphology Refinement & Connected-Component Contours",
    )

    return {
        "step": "step02_morphology_and_contours",
        "feature": "Erosion/Dilation/Opening/Closing & connected-component contour features",
        "source_image": "data/raw_8bit/defect_plate.png",
        "morph_pixel_counts": {
            "raw": int(raw_bin.sum()),
            "eroded": int(eroded.sum()),
            "dilated": int(dilated.sum()),
            "opened": int(opened.sum()),
            "closed_after_open": int(closed.sum()),
        },
        "raw_component_count": int(raw_components),
        "opened_component_count": int(opened_components),
        "filtered_contour_count": len(contours),
        "contours": contours,
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch02 Step 02: Morphology & Contour Features", run_step())

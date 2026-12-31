"""ch05 Step 01: SAM 스타일 양성/음성 포인트 + 박스 프롬프트 ROI 마스크 생성 및 IoU 비교.

[기능 목적]
금속 검사판(`data/raw_8bit/defect_plate.png`)에서 중앙 밝은 부품 내부에 위치한
어두운 하위 부품(Sub-component)을 제외하고 목표 부품만 정밀하게 분리하기 위해,
고전 단일 휘도 임계값 ROI와 SAM(Segment Anything Model) 스타일의
양성 포인트 + 음성 포인트 + 박스 프롬프트 결합 어텐션 마스크의 IoU를 비교합니다.

[핵심 수식/원리]
1. 박스 프라이어(Box Prior):
   B(x, y) = 1  if x1 <= x <= x2 and y1 <= y <= y2 else 0
2. 양성 포인트 어텐션(공간 가우시안 × 휘도 유사도):
   A_pos(x, y) = exp(-d_pos^2 / 2*sigma_s^2) * exp(-(I - I_pos)^2 / 2*sigma_i^2)
3. 음성 포인트 억제(Negative Point Suppression):
   P_neg(x, y) = 1 - alpha * exp(-d_neg^2 / 2*sigma_ns^2) * exp(-(I - I_neg)^2 / 2*sigma_ni^2)
4. 최종 SAM 프롬프트 확률:
   M_sam = (B * A_pos * P_neg) >= tau

[01_beginner.py / 02_expert.py 와의 연결점]
- `01_beginner.py`의 단일 시드 마스크를 확장하여,
- `02_expert.py`의 `sam_prompt_vs_contour_roi()`를 양성 단독 vs 양성+음성+박스 단계별 IoU 비교로 상세화했습니다.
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
from shared.dataset_hub import load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


def _mask_iou(pred: np.ndarray, gt: np.ndarray) -> float:
    """두 이진 마스크 간의 교집합/합집합 비율(IoU)을 계산합니다."""
    return float(np.sum(pred & gt) / max(int(np.sum(pred | gt)), 1))


def sam_prompt_masks(
    gray01: np.ndarray,
    pos_yx: tuple[int, int] = (72, 64),
    neg_yx: tuple[int, int] = (50, 52),
    box_xyxy: tuple[int, int, int, int] = (22, 22, 106, 106),
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """고전 단일 임계값, 양성 포인트 단독, SAM(양성+음성+박스) 마스크를 각각 생성합니다."""
    h, w = gray01.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # [1단계] 고전 전역 통계 기반 단일 임계값 ROI (배경 스펙 및 하위 부품 분리 취약)
    classic_mask = gray01 >= float(gray01.mean() + 0.35 * gray01.std())

    # [2단계] 박스 프라이어 및 양성 포인트 공간·휘도 어텐션 계산
    py, px = pos_yx
    ny, nx = neg_yx
    x1, y1, x2, y2 = box_xyxy
    box_prior = ((xx >= x1) & (xx <= x2) & (yy >= y1) & (yy <= y2)).astype(np.float32)

    pos_dist = np.exp(-((yy - py) ** 2 + (xx - px) ** 2) / (2.0 * 38.0**2))
    pos_sim = np.exp(-((gray01 - gray01[py, px]) ** 2) / (2.0 * 0.13**2))
    pos_only_mask = (box_prior * pos_dist * pos_sim) >= 0.25

    # [3단계] 음성 포인트(어두운 하위 부품 좌표) 억제항을 곱해 원치 않는 내부 영역 배제
    neg_pen = 1.0 - 0.85 * np.exp(-((yy - ny) ** 2 + (xx - nx) ** 2) / (2.0 * 14.0**2)) * np.exp(
        -((gray01 - gray01[ny, nx]) ** 2) / (2.0 * 0.08**2)
    )
    sam_prob = box_prior * pos_dist * pos_sim * neg_pen
    sam_mask = sam_prob >= 0.25
    return classic_mask, pos_only_mask, sam_mask


def run_step() -> dict:
    """SAM 프롬프트 조합별 ROI IoU 및 하위 부품 배제 효과 검증."""
    seed_everything(42)

    with measure_latency() as timer:
        # [1단계] defect_plate.png 로드 및 정규화 그레이스케일 변환
        plate = load_rgb_image("data/raw_8bit/defect_plate.png")
        gray01 = plate.mean(axis=2).astype(np.float32) / 255.0

        # [2단계] 정답 타겟 마스크 구성: 중앙 사각 부품(24:104) 중 어두운 하위 부품(40:64, 42:68) 제외
        yy, xx = np.mgrid[0 : gray01.shape[0], 0 : gray01.shape[1]]
        gt_part = (yy >= 24) & (yy < 104) & (xx >= 24) & (xx < 104)
        gt_sub = (yy >= 40) & (yy < 64) & (xx >= 42) & (xx < 68)
        gt_target = gt_part & ~gt_sub

        # [3단계] 고전 임계값 vs 양성+박스 vs 양성+음성+박스(SAM) 비교
        classic_mask, pos_only_mask, sam_mask = sam_prompt_masks(gray01)

        iou_classic = _mask_iou(classic_mask, gt_target)
        iou_pos_only = _mask_iou(pos_only_mask, gt_target)
        iou_sam = _mask_iou(sam_mask, gt_target)

        # 음성 포인트 영역 내 오검출 픽셀 비율 비교
        sub_fp_pos_only = float(np.mean(pos_only_mask & gt_sub))
        sub_fp_sam = float(np.mean(sam_mask & gt_sub))

    # [4단계] 프롬프트(+/-/Box) 오버레이·마스크 단계별 비교 및 IoU 막대 차트 저장
    prompt_pil = Image.fromarray(plate.copy())
    draw = ImageDraw.Draw(prompt_pil)
    draw.rectangle([22, 22, 106, 106], outline=(0, 220, 255), width=2)
    draw.ellipse([64 - 4, 72 - 4, 64 + 4, 72 + 4], fill=(0, 255, 100))
    draw.ellipse([52 - 4, 50 - 4, 52 + 4, 50 + 4], fill=(255, 60, 60))
    prompt_overlay = np.asarray(prompt_pil, dtype=np.uint8)

    out_path = plot_and_show_panels(
        [
            {"title": "1. Input + Prompts (+/-/Box)", "image": prompt_overlay},
            {"title": "2. Ground Truth Target", "image": gt_target, "cmap": "gray"},
            {"title": f"3. Classic Mask (IoU={iou_classic:.2f})", "image": classic_mask, "cmap": "gray"},
            {"title": f"4. Pos+Box Only (IoU={iou_pos_only:.2f})", "image": pos_only_mask, "cmap": "gray"},
            {"title": f"5. SAM +Neg (IoU={iou_sam:.2f})", "image": sam_mask, "cmap": "gray"},
            {
                "title": "6. ROI Mask IoU Comparison",
                "x": ["Classic", "Pos+Box", "SAM+Neg"],
                "y": [round(iou_classic, 4), round(iou_pos_only, 4), round(iou_sam, 4)],
                "kind": "bar",
            },
        ],
        out_name="ch08_step01_sam_prompt_roi.png",
        suptitle="ch08 Step 01: SAM Pos/Neg Point + Box Prompt ROI Segmentation",
    )

    return {
        "step": "step01",
        "feature": "sam_prompt_roi_mask",
        "prompts": {
            "pos_point_yx": [72, 64],
            "neg_point_yx": [50, 52],
            "box_xyxy": [22, 22, 106, 106],
        },
        "classic_roi_iou": round(iou_classic, 4),
        "pos_box_only_iou": round(iou_pos_only, 4),
        "sam_prompt_roi_iou": round(iou_sam, 4),
        "iou_gain_over_classic": round(iou_sam - iou_classic, 4),
        "sub_component_false_positive_ratio": {
            "without_neg_prompt": round(sub_fp_pos_only, 4),
            "with_neg_prompt": round(sub_fp_sam, 4),
        },
        "sam_mask_ratio": round(float(sam_mask.mean()), 4),
        "latency_ms": round(timer.elapsed_ms, 3),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch05 Step 01: SAM Prompt ROI Mask", run_step())

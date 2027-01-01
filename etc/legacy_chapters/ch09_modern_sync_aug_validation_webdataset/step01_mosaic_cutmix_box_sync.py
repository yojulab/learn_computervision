"""ch06 Step 01: 2x2 Mosaic / MixUp / CutMix 이미지·바운딩박스·라벨 동기화 증강 엔진.

[기능 목적]
최신 객체 검출·분류 학습 파이프라인에서 이미지 픽셀만 변형하고 라벨(박스·마스크·원-핫 가중치)을
갱신하지 않으면 치명적인 라벨 불일치가 발생합니다.
4분할 `Mosaic(2x2)` 합성 시 사분면 오프셋에 따른 박스 좌표 평행 이동·클리핑과
`MixUp` / `CutMix` 합성 시 실제 잘려 붙은 패치 면적 비율에 따른 소프트 라벨 가중치(`lam_adj`)
동기화 갱신을 실습합니다.

[핵심 수식/원리]
1. 2x2 Mosaic 박스·마스크 동기화:
   box_mosaic = clip(box_orig + [ox, oy, ox, oy], 0, [2W, 2H, 2W, 2H])
   (ox, oy) ∈ {(0, 0), (W, 0), (0, H), (W, H)}
2. MixUp 선형 보간:
   I_mix = lam * I_A + (1 - lam) * I_B
   y_mix = lam * y_A + (1 - lam) * y_B
3. CutMix 면적 비율 보정(클리핑된 실제 패치 면적 기준):
   lam_adj = 1 - ((x2 - x1) * (y2 - y1)) / (H * W)
   y_cut = lam_adj * y_A + (1 - lam_adj) * y_B

[01_beginner.py / 02_expert.py 와의 연결점]
- `01_beginner.py`의 단일 좌우 반전 박스 동기화에서 출발해,
- `02_expert.py`의 `mosaic_4_panel()`과 `cutmix_pair()` 동기화 엔진을 독립 실행 단계로 분리했습니다.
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
from shared.dataset_hub import ensure_lecture_dataset, load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


def mosaic_4_panel(
    images: list[np.ndarray],
    boxes_list: list[np.ndarray],
    masks_list: list[np.ndarray],
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """4장의 타일 영상과 박스·마스크를 2x2 캔버스에 배치하며 좌표를 동기화합니다."""
    h, w, c = images[0].shape
    canvas = np.zeros((2 * h, 2 * w, c), dtype=np.uint8)
    mask_canvas = np.zeros((2 * h, 2 * w), dtype=np.uint8)
    offsets = [(0, 0), (w, 0), (0, h), (w, h)]
    all_boxes = []

    for img, boxes, msk, (ox, oy) in zip(images[:4], boxes_list[:4], masks_list[:4], offsets):
        # [1단계] 이미지 타일 및 이진 마스크를 각 사분면에 복사
        canvas[oy : oy + h, ox : ox + w] = img
        mask_canvas[oy : oy + h, ox : ox + w] = msk

        # [2단계] 사분면 오프셋(ox, oy)을 박스 좌표에 더하고 전체 캔버스 경계로 클리핑
        shifted = boxes.astype(np.float32) + np.array([ox, oy, ox, oy], dtype=np.float32)
        shifted[:, [0, 2]] = np.clip(shifted[:, [0, 2]], 0, 2 * w)
        shifted[:, [1, 3]] = np.clip(shifted[:, [1, 3]], 0, 2 * h)
        all_boxes.append(shifted)

    return canvas, np.vstack(all_boxes), mask_canvas


def cutmix_pair(
    img_a: np.ndarray,
    img_b: np.ndarray,
    y_a: np.ndarray,
    y_b: np.ndarray,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray, float, tuple[int, int, int, int]]:
    """Beta 분포로 패치 영역을 잘라 붙이고 실제 면적 비율로 소프트 라벨을 재계산합니다."""
    h, w, _ = img_a.shape
    lam = float(rng.beta(1.0, 1.0))
    rat = np.sqrt(1.0 - lam)
    cw, ch = max(2, int(w * rat)), max(2, int(h * rat))
    cx, cy = int(rng.integers(0, w)), int(rng.integers(0, h))
    x1, x2 = max(cx - cw // 2, 0), min(cx + cw // 2, w)
    y1, y2 = max(cy - ch // 2, 0), min(cy + ch // 2, h)

    out = img_a.copy()
    out[y1:y2, x1:x2] = img_b[y1:y2, x1:x2]
    # [3단계] 경계 클리핑 이후의 실제 패치 넓이 기준으로 혼합 가중치(lam_adj) 보정
    lam_adj = 1.0 - ((x2 - x1) * (y2 - y1) / float(h * w))
    soft_y = lam_adj * y_a + (1.0 - lam_adj) * y_b
    return out, soft_y, float(lam_adj), (x1, y1, x2, y2)


def run_step(tile_size: int = 64, mixup_lam: float = 0.65) -> dict:
    """Mosaic(2x2) + MixUp + CutMix 동기화 증강 및 좌표·가중치 정합성 검증."""
    seed_everything(42)
    ensure_lecture_dataset()
    rng = np.random.default_rng(42)

    with measure_latency() as timer:
        # [1단계] 실제 PCB 및 금속 결함판 영상을 tile_size x tile_size로 준비
        pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
        plate = load_rgb_image("data/raw_8bit/defect_plate.png")
        pcb_t = np.asarray(Image.fromarray(pcb).resize((tile_size, tile_size), Image.Resampling.BILINEAR))
        plate_t = np.asarray(Image.fromarray(plate).resize((tile_size, tile_size), Image.Resampling.BILINEAR))

        # [2단계] 4개 타일 이미지·박스·마스크 구성 후 2x2 Mosaic 동기화
        imgs = [pcb_t, plate_t, pcb_t[:, ::-1, :], plate_t[::-1, :, :]]
        boxes = [np.array([[10, 10, tile_size // 2, tile_size // 2]], dtype=np.float32) for _ in range(4)]
        masks = [np.zeros((tile_size, tile_size), dtype=np.uint8) for _ in range(4)]
        for m in masks:
            m[10 : tile_size // 2, 10 : tile_size // 2] = 1

        mosaic_img, mosaic_boxes, mosaic_mask = mosaic_4_panel(imgs, boxes, masks)

        # [3단계] MixUp 및 CutMix 수행 및 소프트 라벨 합(1.0 보존) 검증
        ya = np.array([1.0, 0.0, 0.0], dtype=np.float32)
        yb = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        mixup_img = np.clip(
            mixup_lam * pcb_t.astype(np.float32) + (1.0 - mixup_lam) * plate_t.astype(np.float32),
            0,
            255,
        ).astype(np.uint8)
        mixup_y = mixup_lam * ya + (1.0 - mixup_lam) * yb

        cut_img, cut_y, lam_adj, patch_xyxy = cutmix_pair(pcb_t, plate_t, ya, yb, rng)

    # [4단계] 2x2 Mosaic(박스·마스크 동기화), MixUp, CutMix 다중 패널 시각화 저장
    mosaic_pil = Image.fromarray(mosaic_img.copy())
    m_draw = ImageDraw.Draw(mosaic_pil)
    for b in mosaic_boxes:
        m_draw.rectangle([float(b[0]), float(b[1]), float(b[2]), float(b[3])], outline=(0, 255, 128), width=2)
    mosaic_vis = np.asarray(mosaic_pil, dtype=np.uint8)

    cut_pil = Image.fromarray(cut_img.copy())
    c_draw = ImageDraw.Draw(cut_pil)
    c_draw.rectangle(list(patch_xyxy), outline=(255, 220, 0), width=2)
    cutmix_vis = np.asarray(cut_pil, dtype=np.uint8)

    out_path = plot_and_show_panels(
        [
            {"title": "1. Tile A (PCB)", "image": pcb_t},
            {"title": "2. Tile B (Defect Plate)", "image": plate_t},
            {"title": "3. 2x2 Mosaic + Sync Boxes", "image": mosaic_vis},
            {"title": "4. Mosaic Sync Mask", "image": mosaic_mask > 0, "cmap": "gray"},
            {"title": f"5. MixUp (lam={mixup_lam})", "image": mixup_img},
            {"title": f"6. CutMix (lam_adj={lam_adj:.2f})", "image": cutmix_vis},
        ],
        out_name="ch09_step01_mosaic_cutmix.png",
        suptitle="ch09 Step 01: Synchronized Mosaic(2x2), MixUp & CutMix Augmentation",
    )

    return {
        "step": "step01",
        "feature": "mosaic_cutmix_box_sync",
        "mosaic_shape": list(mosaic_img.shape),
        "mosaic_box_count": int(len(mosaic_boxes)),
        "mosaic_boxes_xyxy": [[round(float(v), 1) for v in b] for b in mosaic_boxes],
        "mosaic_mask_pixels": int(mosaic_mask.sum()),
        "mixup": {
            "lambda": mixup_lam,
            "soft_label": [round(float(v), 4) for v in mixup_y],
            "output_mean_intensity": round(float(mixup_img.mean()), 3),
        },
        "cutmix": {
            "patch_xyxy": list(patch_xyxy),
            "lam_adj": round(lam_adj, 4),
            "soft_label": [round(float(v), 4) for v in cut_y],
            "label_sum": round(float(cut_y.sum()), 6),
            "output_shape": list(cut_img.shape),
        },
        "latency_ms": round(timer.elapsed_ms, 3),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch06 Step 01: Sync Mosaic/MixUp/CutMix", run_step())

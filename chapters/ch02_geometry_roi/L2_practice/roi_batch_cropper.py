"""ROI 좌표 목록(roi_targets.json) 기반 일괄 크롭 및 Letterbox 패딩 CLI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# 스크립트 기준 3단계 상위(저장소 루트)를 sys.path에 추가해 shared 모듈을 임포트합니다.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cv2
import numpy as np

from shared.config import OUTPUT_DIR, SAMPLES_DIR, ensure_samples
from shared.viz_utils import draw_labeled_boxes, save_comparison_grid, save_image


def letterbox_resize(
    img: np.ndarray,
    target_size: tuple[int, int] = (224, 224),
    pad_color: tuple[int, int, int] = (114, 114, 114),
) -> tuple[np.ndarray, float, tuple[int, int]]:
    """종횡비를 유지하며 target_size(W, H) 캔버스 중앙에 배치하고 패딩을 채웁니다."""
    # 가로·세로 비율 중 더 작은 배율을 택해 이미지가 찌그러지지 않게 맞춥니다.
    target_w, target_h = target_size
    h, w = img.shape[:2]
    scale = min(target_w / max(w, 1), target_h / max(h, 1))
    new_w = max(1, int(round(w * scale)))
    new_h = max(1, int(round(h * scale)))

    # 축소 시 INTER_AREA, 확대 시 INTER_LINEAR를 써서 화질 손실을 줄입니다.
    interp = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LINEAR
    resized = cv2.resize(img, (new_w, new_h), interpolation=interp)

    # 남은 여백은 YOLO 등에서 표준으로 쓰는 중립 회색(114, 114, 114)으로 채웁니다.
    canvas = np.full((target_h, target_w, 3), pad_color, dtype=np.uint8)
    pad_x = (target_w - new_w) // 2
    pad_y = (target_h - new_h) // 2
    canvas[pad_y : pad_y + new_h, pad_x : pad_x + new_w] = resized
    return canvas, scale, (pad_x, pad_y)


def clip_xyxy(box: list[int], width: int, height: int) -> tuple[int, int, int, int]:
    """xyxy 좌표를 이미지 경계 내부로 안전하게 클리핑합니다."""
    x1, y1, x2, y2 = box
    x1 = max(0, min(x1, width - 1))
    y1 = max(0, min(y1, height - 1))
    x2 = max(x1 + 1, min(x2, width))
    y2 = max(y1 + 1, min(y2, height))
    return x1, y1, x2, y2


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="ROI 일괄 크롭 및 Letterbox 패딩 도구")
    parser.add_argument(
        "--targets-json",
        type=Path,
        default=SAMPLES_DIR / "roi_targets.json",
        help="ROI 좌표 JSON 경로",
    )
    parser.add_argument(
        "--size",
        type=int,
        default=224,
        help="Letterbox 정사각형 출력 크기 (기본값: 224)",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=OUTPUT_DIR / "ch02_geometry_roi" / "roi_crops",
        help="크롭 결과 저장 디렉터리",
    )
    return parser.parse_args()


def main() -> None:
    ensure_samples()
    args = parse_args()
    meta = json.loads(args.targets_json.read_text(encoding="utf-8"))
    img_path = args.targets_json.parent / meta["image"]
    img_bgr = cv2.imread(str(img_path), cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise FileNotFoundError(f"이미지를 읽을 수 없습니다: {img_path}")

    h, w = img_bgr.shape[:2]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    target_wh = (args.size, args.size)

    boxes = []
    labels = []
    vis_images: list[np.ndarray] = []
    vis_titles: list[str] = []

    for roi in meta["rois"]:
        name = roi["name"]
        x1, y1, x2, y2 = clip_xyxy(roi["xyxy"], w, h)
        crop = img_bgr[y1:y2, x1:x2]
        boxed, scale, (px, py) = letterbox_resize(crop, target_size=target_wh)

        save_image(crop, args.out_dir / f"{name}_raw.png")
        save_image(boxed, args.out_dir / f"{name}_letterbox_{args.size}.png")
        boxes.append([x1, y1, x2, y2])
        labels.append(name)
        vis_images.append(boxed)
        vis_titles.append(f"{name} (s={scale:.2f})")
        print(
            f"[{name:<12}] crop=({crop.shape[1]}x{crop.shape[0]}) -> "
            f"letterbox={args.size} pad=({px},{py})"
        )

    annotated = draw_labeled_boxes(img_bgr, boxes, labels=labels)
    save_image(annotated, args.out_dir / "roi_overview_boxes.png")

    grid_path = save_comparison_grid(
        images=[annotated, *vis_images],
        titles=["Overview ROIs", *vis_titles],
        out_path=args.out_dir / "roi_letterbox_grid.png",
        suptitle=f"Ch02 L2: ROI Batch Cropper & Letterbox ({args.size}x{args.size})",
        cols=min(5, 1 + len(vis_images)),
    )
    print(f"[완료] ROI Letterbox 그리드 저장: {grid_path}")


if __name__ == "__main__":
    main()

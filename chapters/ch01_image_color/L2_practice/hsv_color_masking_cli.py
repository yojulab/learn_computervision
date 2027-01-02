"""HSV 색 공간 기반 색상 마스킹 CLI 도구 (빨강/초록/파랑/노랑 지원)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# 스크립트 위치 기준 3단계 상위(저장소 루트)를 모듈 검색 경로에 추가합니다.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cv2
import numpy as np

from shared.config import OUTPUT_DIR, SAMPLES_DIR, ensure_samples
from shared.viz_utils import save_comparison_grid, save_image

# OpenCV 8-bit HSV 기준 색상 범위 (H: 0~179, S/V: 0~255)
COLOR_RANGES: dict[str, list[tuple[tuple[int, int, int], tuple[int, int, int]]]] = {
    # 빨강은 Hue 0° 부근과 180° 부근에 걸쳐 있으므로 두 구간을 OR 결합
    "red": [((0, 90, 60), (12, 255, 255)), ((165, 90, 60), (179, 255, 255))],
    "green": [((38, 70, 50), (85, 255, 255))],
    "blue": [((95, 80, 50), (130, 255, 255))],
    "yellow": [((18, 90, 70), (35, 255, 255))],
}


def build_color_mask(img_bgr: np.ndarray, color: str, morph_kernel: int = 5) -> np.ndarray:
    """지정 색상의 HSV 이진 마스크를 생성하고 모폴로지 정제를 수행합니다."""
    # 조명 변화에 강하도록 BGR -> HSV 변환 후 색상(H) 범위로 픽셀을 걸러냅니다.
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
    for lower, upper in COLOR_RANGES[color]:
        mask = cv2.bitwise_or(mask, cv2.inRange(hsv, np.array(lower), np.array(upper)))

    # 열기(OPEN)로 작은 점 잡음을 제거하고 닫기(CLOSE)로 마스크 내부 구멍을 메웁니다.
    if morph_kernel >= 3:
        k = morph_kernel if morph_kernel % 2 == 1 else morph_kernel + 1
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    return mask


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="HSV 색상 마스킹 CLI")
    parser.add_argument(
        "--input",
        type=Path,
        default=SAMPLES_DIR / "part_lowlight.png",
        help="입력 BGR 이미지 경로",
    )
    parser.add_argument(
        "--color",
        choices=[*COLOR_RANGES.keys(), "all"],
        default="all",
        help="추출할 색상 (기본값: all)",
    )
    parser.add_argument(
        "--kernel",
        type=int,
        default=5,
        help="모폴로지 정제 커널 크기 (홀수 권장, 기본값: 5)",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=OUTPUT_DIR / "ch01_image_color" / "hsv_masking",
        help="결과 저장 디렉터리",
    )
    return parser.parse_args()


def main() -> None:
    ensure_samples()
    args = parse_args()
    img_bgr = cv2.imread(str(args.input), cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise FileNotFoundError(f"이미지를 읽을 수 없습니다: {args.input}")

    target_colors = list(COLOR_RANGES.keys()) if args.color == "all" else [args.color]
    args.out_dir.mkdir(parents=True, exist_ok=True)

    vis_images: list[np.ndarray] = [img_bgr]
    vis_titles: list[str] = ["Original BGR"]
    total_pixels = img_bgr.shape[0] * img_bgr.shape[1]

    for color in target_colors:
        mask = build_color_mask(img_bgr, color, morph_kernel=args.kernel)
        masked = cv2.bitwise_and(img_bgr, img_bgr, mask=mask)
        ratio = (int(np.count_nonzero(mask)) / total_pixels) * 100.0
        print(f"[{color:<6}] 검출 픽셀 비율: {ratio:5.2f}% ({int(np.count_nonzero(mask)):,} px)")

        save_image(mask, args.out_dir / f"{args.input.stem}_{color}_mask.png")
        save_image(masked, args.out_dir / f"{args.input.stem}_{color}_masked.png")
        vis_images.append(masked)
        vis_titles.append(f"{color.upper()} ({ratio:.2f}%)")

    grid_path = save_comparison_grid(
        images=vis_images,
        titles=vis_titles,
        out_path=args.out_dir / f"{args.input.stem}_hsv_grid.png",
        suptitle="Ch01 L2: HSV Color Masking Results",
        cols=min(5, len(vis_images)),
    )
    print(f"[완료] 마스킹 요약 그리드 저장: {grid_path}")


if __name__ == "__main__":
    main()

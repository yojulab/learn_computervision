"""배치 폴더 내 부품 이미지를 HSV / CIE-LAB / GRAY 색 공간으로 일괄 변환하는 CLI."""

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

CONVERSIONS: dict[str, int] = {
    "gray": cv2.COLOR_BGR2GRAY,
    "hsv": cv2.COLOR_BGR2HSV,
    "lab": cv2.COLOR_BGR2LAB,
}


def convert_directory(in_dir: Path, out_dir: Path, spaces: list[str]) -> list[tuple[str, str, str]]:
    """디렉터리 내 PNG/JPG 이미지를 지정된 색 공간으로 일괄 변환하고 요약 통계를 반환합니다."""
    # 확장자를 소문자로 통일해 .PNG / .JPG 등 대문자 파일도 누락 없이 수집합니다.
    image_paths = sorted(
        p for p in in_dir.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg"}
    )
    if not image_paths:
        raise FileNotFoundError(f"변환할 이미지가 없습니다: {in_dir}")

    summary: list[tuple[str, str, str]] = []
    sample_vis: list[np.ndarray] = []
    sample_titles: list[str] = []

    for idx, img_path in enumerate(image_paths):
        img_bgr = cv2.imread(str(img_path), cv2.IMREAD_COLOR)
        if img_bgr is None:
            continue
        if idx == 0:
            sample_vis.append(img_bgr)
            sample_titles.append(f"{img_path.name} (BGR)")

        for space in spaces:
            converted = cv2.cvtColor(img_bgr, CONVERSIONS[space])
            dst_path = out_dir / space / f"{img_path.stem}_{space}.png"
            save_image(converted, dst_path)
            mean_str = f"{float(converted.mean()):.1f}"
            summary.append((img_path.name, space.upper(), mean_str))
            if idx == 0:
                if space == "gray":
                    sample_vis.append(converted)
                    sample_titles.append("GRAY")
                else:
                    # 채널 0(H 또는 L)을 대표 미리보기로 표시
                    sample_vis.append(converted[:, :, 0])
                    ch_label = "H" if space == "hsv" else "L"
                    sample_titles.append(f"{space.upper()} ({ch_label} ch)")

    if sample_vis:
        save_comparison_grid(
            images=sample_vis,
            titles=sample_titles,
            out_path=out_dir / "batch_preview_grid.png",
            suptitle="Ch01 L2: Batch Color Space Conversion Preview",
            cols=len(sample_vis),
        )
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="배치 색 공간 변환기")
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=SAMPLES_DIR / "batch_parts",
        help="입력 이미지 폴더 경로",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=OUTPUT_DIR / "ch01_image_color" / "batch_converted",
        help="출력 루트 디렉터리",
    )
    parser.add_argument(
        "--spaces",
        nargs="+",
        choices=list(CONVERSIONS.keys()),
        default=["hsv", "lab", "gray"],
        help="변환할 색 공간 목록",
    )
    return parser.parse_args()


def main() -> None:
    ensure_samples()
    args = parse_args()
    summary = convert_directory(args.input_dir, args.out_dir, args.spaces)
    print(f"[완료] 총 {len(summary)}건 변환 완료 -> {args.out_dir}")
    for fname, space, mean_str in summary:
        print(f"  - {fname:<12} | {space:<4} | mean={mean_str}")


if __name__ == "__main__":
    main()

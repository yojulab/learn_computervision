"""이진화 기법별 실행 시간 및 결함/전경 영역 분리 성능 벤치마크 CLI."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

# 스크립트 기준 3단계 상위(저장소 루트)를 sys.path에 추가해 shared 모듈을 임포트합니다.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cv2
import numpy as np

from shared.config import OUTPUT_DIR, SAMPLES_DIR, ensure_samples
from shared.viz_utils import save_comparison_grid


def benchmark_methods(gray: np.ndarray, repeats: int = 20) -> list[dict[str, object]]:
    """Global, Otsu, Adaptive Mean/Gaussian, Triangle 이진화를 반복 벤치마크합니다."""
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    methods = [
        ("Fixed_127", lambda im: cv2.threshold(im, 127, 255, cv2.THRESH_BINARY_INV)[1]),
        ("Otsu", lambda im: cv2.threshold(im, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]),
        (
            "Triangle",
            lambda im: cv2.threshold(im, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_TRIANGLE)[1],
        ),
        (
            "AdaptMean",
            lambda im: cv2.adaptiveThreshold(
                im, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 21, 6
            ),
        ),
        (
            "AdaptGauss",
            lambda im: cv2.adaptiveThreshold(
                im, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 21, 6
            ),
        ),
    ]

    results: list[dict[str, object]] = []
    for name, fn in methods:
        # Warm-up 1회 실행 후 정밀 타이머(perf_counter)로 평균 소요 시간(ms)을 잽니다.
        mask = fn(blur)
        t0 = time.perf_counter()
        for _ in range(repeats):
            mask = fn(blur)
        elapsed_ms = ((time.perf_counter() - t0) / repeats) * 1000.0
        # 배경(0)을 제외한 연결 요소(connectedComponents - 1) 개수로 파편화 정도를 봅니다.
        fg_ratio = (int(np.count_nonzero(mask)) / mask.size) * 100.0
        n_labels, _ = cv2.connectedComponents(mask)
        results.append(
            {
                "name": name,
                "ms": elapsed_ms,
                "fg_pct": fg_ratio,
                "components": max(0, n_labels - 1),
                "mask": mask,
            }
        )
    return results


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="이진화 기법 벤치마크")
    parser.add_argument(
        "--input",
        type=Path,
        default=SAMPLES_DIR / "part_lowlight.png",
        help="입력 이미지 경로",
    )
    parser.add_argument("--repeats", type=int, default=20, help="반복 측정 횟수")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=OUTPUT_DIR / "ch03_histogram_filter" / "threshold_benchmark",
        help="결과 저장 디렉터리",
    )
    return parser.parse_args()


def main() -> None:
    ensure_samples()
    args = parse_args()
    img_bgr = cv2.imread(str(args.input), cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise FileNotFoundError(f"이미지를 읽을 수 없습니다: {args.input}")
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    results = benchmark_methods(gray, repeats=args.repeats)
    print(f"{'Method':<12} | {'Avg(ms)':>8} | {'FG(%)':>7} | {'Components':>10}")
    print("-" * 46)
    for r in results:
        print(f"{r['name']:<12} | {r['ms']:8.3f} | {r['fg_pct']:7.2f} | {r['components']:10d}")

    grid_path = save_comparison_grid(
        images=[gray, *[r["mask"] for r in results]],
        titles=["Grayscale", *[f"{r['name']} ({r['ms']:.2f}ms)" for r in results]],
        out_path=args.out_dir / "threshold_benchmark_grid.png",
        suptitle="Ch03 L2: Thresholding Benchmark (Speed & Foreground Ratio)",
        cols=3,
    )
    print(f"[완료] 벤치마크 그리드 저장: {grid_path}")


if __name__ == "__main__":
    main()

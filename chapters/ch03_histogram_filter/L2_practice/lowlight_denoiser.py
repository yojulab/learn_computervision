"""저조도 부품 이미지를 위한 Bilateral + LAB CLAHE + 감마 보정 파이프라인 CLI."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# 스크립트 기준 3단계 상위(저장소 루트)를 sys.path에 추가해 shared 모듈을 임포트합니다.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cv2
import numpy as np

from shared.config import OUTPUT_DIR, SAMPLES_DIR, ensure_samples
from shared.viz_utils import save_comparison_grid, save_image


def apply_gamma(img_bgr: np.ndarray, gamma: float = 0.8) -> np.ndarray:
    """LUT 기반 감마 보정을 적용합니다 (gamma < 1.0이면 암부 밝기 상승)."""
    inv = np.clip(gamma, 0.1, 5.0)
    lut = np.array([((i / 255.0) ** inv) * 255.0 for i in range(256)], dtype=np.uint8)
    return cv2.LUT(img_bgr, lut)


def enhance_lowlight(
    img_bgr: np.ndarray,
    gamma: float = 0.78,
    clip_limit: float = 2.2,
    tile_size: int = 8,
    bilateral_d: int = 7,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(감마 보정 -> Bilateral 노이즈 제거 -> LAB CLAHE) 단계별 결과를 반환합니다."""
    # 1) 감마(<1)로 어두운 영역의 신호를 먼저 끌어올린 뒤
    gamma_img = apply_gamma(img_bgr, gamma=gamma)
    # 2) 에지 보존형 Bilateral 필터로 증폭된 노이즈만 부드럽게 누릅니다.
    denoised = cv2.bilateralFilter(gamma_img, d=bilateral_d, sigmaColor=45, sigmaSpace=45)

    # 3) LAB 명도(L) 채널에만 CLAHE를 적용해 색 왜곡 없이 국소 대비를 개선합니다.
    lab = cv2.cvtColor(denoised, cv2.COLOR_BGR2LAB)
    l_ch, a_ch, b_ch = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_size, tile_size))
    l_enh = clahe.apply(l_ch)
    final = cv2.cvtColor(cv2.merge([l_enh, a_ch, b_ch]), cv2.COLOR_LAB2BGR)
    return gamma_img, denoised, final


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="저조도 이미지 노이즈 제거 및 대비 개선기")
    parser.add_argument(
        "--input",
        type=Path,
        default=SAMPLES_DIR / "part_lowlight.png",
        help="입력 저조도 이미지 경로",
    )
    parser.add_argument("--gamma", type=float, default=0.78, help="감마 값 (<1 밝게)")
    parser.add_argument("--clip", type=float, default=2.2, help="CLAHE clipLimit")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=OUTPUT_DIR / "ch03_histogram_filter" / "lowlight_denoiser",
        help="결과 저장 디렉터리",
    )
    return parser.parse_args()


def main() -> None:
    ensure_samples()
    args = parse_args()
    img_bgr = cv2.imread(str(args.input), cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise FileNotFoundError(f"이미지를 읽을 수 없습니다: {args.input}")

    gamma_img, denoised, final = enhance_lowlight(img_bgr, gamma=args.gamma, clip_limit=args.clip)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    out_final = save_image(final, args.out_dir / f"{args.input.stem}_enhanced.png")
    orig_g = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    fin_g = cv2.cvtColor(final, cv2.COLOR_BGR2GRAY)
    print(
        f"평균 휘도: {orig_g.mean():.1f} -> {fin_g.mean():.1f} | "
        f"표준편차: {orig_g.std():.1f} -> {fin_g.std():.1f}"
    )

    grid_path = save_comparison_grid(
        images=[img_bgr, gamma_img, denoised, final],
        titles=[
            "1. Original",
            f"2. Gamma ({args.gamma})",
            "3. Bilateral Denoise",
            f"4. LAB CLAHE ({args.clip})",
        ],
        out_path=args.out_dir / f"{args.input.stem}_pipeline_grid.png",
        suptitle="Ch03 L2: Lowlight Denoising & Contrast Enhancement Pipeline",
        cols=4,
    )
    print(f"[완료] 최종 결과 저장: {out_final}")
    print(f"[완료] 파이프라인 비교 저장: {grid_path}")


if __name__ == "__main__":
    main()

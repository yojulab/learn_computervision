# %% [markdown]
# # 02. 히스토그램 평활화(HE) vs CLAHE 국소 대비 개선
#
# 전역 히스토그램 평활화(Global HE)와 타일 단위 대비 제한 적응형 평활화(**CLAHE**)를
# Grayscale 및 CIE-LAB(L 채널) 환경에서 비교해 불균일 조명과 반사(glare) 영역의
# 과포화 억제 효과를 확인합니다.

# %%
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cv2

from shared.config import OUTPUT_DIR, SAMPLES_DIR, ensure_samples
from shared.viz_utils import save_comparison_grid


def apply_clahe_lab(img_bgr, clip_limit: float = 2.0, tile_grid: tuple[int, int] = (8, 8)):
    """컬러 색조를 보존하면서 LAB L 채널에만 CLAHE를 적용합니다."""
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    l_ch, a_ch, b_ch = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid)
    l_eq = clahe.apply(l_ch)
    return cv2.cvtColor(cv2.merge([l_eq, a_ch, b_ch]), cv2.COLOR_LAB2BGR)


def main() -> None:
    """Global HE와 CLAHE(Grayscale 및 LAB L 채널)의 대비 개선 효과를 비교합니다."""
    ensure_samples()
    out_dir = OUTPUT_DIR / "ch03_histogram_filter" / "02_he_clahe"
    out_dir.mkdir(parents=True, exist_ok=True)

    img_bgr = cv2.imread(str(SAMPLES_DIR / "part_lowlight.png"), cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise FileNotFoundError("part_lowlight.png 이미지를 읽을 수 없습니다.")
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    # %%
    he_gray = cv2.equalizeHist(gray)
    clahe_c2 = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)
    clahe_c4 = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8, 8)).apply(gray)

    lab_clahe = apply_clahe_lab(img_bgr, clip_limit=2.5, tile_grid=(8, 8))

    print(
        f"표준편차(대비 지표): orig={gray.std():.1f} | HE={he_gray.std():.1f} | "
        f"CLAHE(2.0)={clahe_c2.std():.1f} | CLAHE(4.0)={clahe_c4.std():.1f}"
    )

    grid_gray = save_comparison_grid(
        images=[gray, he_gray, clahe_c2, clahe_c4],
        titles=["Original Gray", "Global HE", "CLAHE (clip=2.0)", "CLAHE (clip=4.0)"],
        out_path=out_dir / "comparison_he_clahe_gray.png",
        suptitle="Ch03-02: Global HE vs CLAHE (Grayscale)",
        cols=4,
    )
    grid_color = save_comparison_grid(
        images=[img_bgr, lab_clahe],
        titles=["Original BGR (Lowlight+Glare)", "LAB L-Channel CLAHE (clip=2.5)"],
        out_path=out_dir / "comparison_he_clahe_lab.png",
        suptitle="Ch03-02: Color-Preserving CLAHE in CIE-LAB",
        cols=2,
    )
    print(f"[완료] Grayscale HE/CLAHE 저장: {grid_gray}")
    print(f"[완료] LAB CLAHE 저장: {grid_color}")


if __name__ == "__main__":
    main()

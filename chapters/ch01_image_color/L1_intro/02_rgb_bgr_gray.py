# %% [markdown]
# # 02. BGR ↔ RGB 채널 순서와 Grayscale 변환
#
# OpenCV는 기본 채널 순서가 **BGR**인 반면, Matplotlib·PyTorch·PIL 등은 **RGB**를 사용합니다.
# 채널 순서를 변환하지 않을 때의 색상 왜곡을 확인하고, ITU-R BT.601 가중 평균 기반
# Grayscale 변환을 직접 NumPy 수식으로 구현해 `cv2.cvtColor` 결과와 비교합니다.

# %%
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cv2
import numpy as np

from shared.config import OUTPUT_DIR, SAMPLES_DIR, ensure_samples
from shared.viz_utils import bgr_to_rgb, save_comparison_grid


def main() -> None:
    """BGR/RGB 채널 반전, 채널 분리, Grayscale 수동/OpenCV 변환을 비교합니다."""
    ensure_samples()
    out_dir = OUTPUT_DIR / "ch01_image_color" / "02_rgb_bgr_gray"
    out_dir.mkdir(parents=True, exist_ok=True)

    img_bgr = cv2.imread(str(SAMPLES_DIR / "part_lowlight.png"), cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise FileNotFoundError("part_lowlight.png 이미지를 읽을 수 없습니다.")

    # %%
    # BGR -> RGB 올바른 변환 vs 잘못된 표시 시뮬레이션
    img_rgb = bgr_to_rgb(img_bgr)
    b_ch, g_ch, r_ch = cv2.split(img_bgr)

    # BT.601 가중치 기반 수동 Grayscale 변환
    gray_cv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    gray_manual = np.round(0.114 * b_ch + 0.587 * g_ch + 0.299 * r_ch).astype(np.uint8)
    max_diff = int(np.max(np.abs(gray_cv.astype(np.int16) - gray_manual.astype(np.int16))))
    print(f"Grayscale 최대 픽셀 오차 (cv2 vs BT.601 수동): {max_diff}")

    # %%
    # RGB로 가정(assume_bgr=False)해서 그리면 BGR 원본은 빨강/파랑이 뒤바뀌어 보임
    grid_path = save_comparison_grid(
        images=[img_bgr, img_rgb, gray_cv, gray_manual],
        titles=[
            "Wrong: BGR shown as RGB",
            "Correct: BGR -> RGB",
            "cv2 BGR2GRAY",
            "Manual BT.601 Gray",
        ],
        out_path=out_dir / "comparison_bgr_rgb_gray.png",
        suptitle="Ch01-02: BGR vs RGB Channel Order & Grayscale",
        cols=4,
        assume_bgr=False,
    )

    channels_path = save_comparison_grid(
        images=[r_ch, g_ch, b_ch, cv2.absdiff(gray_cv, gray_manual) * 50],
        titles=["Red Channel", "Green Channel", "Blue Channel", "Gray Diff x50"],
        out_path=out_dir / "comparison_channels.png",
        suptitle="Ch01-02: Individual Color Channels (BGR Split)",
        cols=4,
    )
    print(f"[완료] 채널 순서 비교 저장: {grid_path}")
    print(f"[완료] 개별 채널 비교 저장: {channels_path}")


if __name__ == "__main__":
    main()

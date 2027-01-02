"""이미지 전처리 & 컴퓨터 비전 기초 (learn_cv_preprocessing) 헤드리스 시각화 유틸리티."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import cv2
import matplotlib

# pyplot을 임포트하기 전에 Agg(비대화형 파일 저장용) 백엔드를 먼저 지정해야 합니다.
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def bgr_to_rgb(img: np.ndarray) -> np.ndarray:
    """OpenCV BGR 이미지를 Matplotlib 표시용 RGB로 변환합니다."""
    # 2차원 그레이스케일(H, W)은 3채널 RGB(H, W, 3)로 확장하고,
    # 3차원 BGR(H, W, 3)은 빨강(R)과 파랑(B) 채널 위치를 맞바꿉니다.
    if img.ndim == 2:
        return cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def gray_to_rgb(img: np.ndarray) -> np.ndarray:
    """그레이스케일(H, W) 이미지를 3채널 RGB(H, W, 3)로 변환합니다."""
    # 이미 3채널 이미지라면 불필요한 변환 없이 그대로 반환합니다.
    if img.ndim == 3 and img.shape[2] == 3:
        return img
    return cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)


def save_image(img: np.ndarray, out_path: Path | str) -> Path:
    """디렉터리를 자동 생성한 뒤 이미지를 파일로 저장합니다."""
    # cv2.imwrite는 상위 폴더가 없으면 False를 반환하므로 먼저 mkdir를 수행합니다.
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(path), img):
        raise IOError(f"이미지 저장 실패: {path}")
    return path


def save_comparison_grid(
    images: Sequence[np.ndarray],
    titles: Sequence[str],
    out_path: Path | str,
    suptitle: str = "",
    cols: int | None = None,
    assume_bgr: bool = True,
    figsize: tuple[float, float] | None = None,
) -> Path:
    """여러 이미지를 Matplotlib 그리드 비교 이미지로 저장합니다 (헤드리스 안전)."""
    n = len(images)
    if n == 0:
        raise ValueError("images가 비어 있습니다.")
    # 열 수가 없으면 최대 4열로 배치하고, 필요한 행 수를 올림 나눗셈으로 계산합니다.
    n_cols = cols or min(4, n)
    n_rows = (n + n_cols - 1) // n_cols
    if figsize is None:
        figsize = (4.0 * n_cols, 3.4 * n_rows)

    fig, axes = plt.subplots(n_rows, n_cols, figsize=figsize)
    # 이미지가 1장일 때도 반복문이 동일하게 돌도록 1차원 배열로 평탄화합니다.
    axes_flat = np.atleast_1d(axes).ravel()
    for idx, ax in enumerate(axes_flat):
        if idx < n:
            im = images[idx]
            # 2차원(H, W)은 흑백 cmap, 3차원(H, W, 3)은 assume_bgr 여부에 따라 RGB로 표시합니다.
            if im.ndim == 2:
                ax.imshow(im, cmap="gray")
            elif assume_bgr:
                ax.imshow(bgr_to_rgb(im))
            else:
                ax.imshow(im)
            ax.set_title(titles[idx] if idx < len(titles) else f"img_{idx}", fontsize=10)
        ax.axis("off")

    if suptitle:
        fig.suptitle(suptitle, fontsize=12, fontweight="bold")
    fig.tight_layout()
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # 메모리 누수를 막기 위해 파일 저장 직후 반드시 figure 객체를 닫습니다(plt.close).
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path


def draw_labeled_boxes(
    img_bgr: np.ndarray,
    boxes: Sequence[Sequence[float]],
    labels: Sequence[str] | None = None,
    colors: Sequence[tuple[int, int, int]] | None = None,
    thickness: int = 2,
) -> np.ndarray:
    """BGR 이미지 위에 xyxy 바운딩박스와 영문/숫자 텍스트 라벨을 그립니다."""
    # 원본 배열을 직접 수정하지 않도록 copy()로 캔버스 복사본을 만듭니다.
    canvas = img_bgr.copy()
    # OpenCV 색상 튜플은 (B, G, R) 순서입니다.
    palette = [
        (0, 220, 120),
        (255, 160, 0),
        (0, 140, 255),
        (220, 80, 220),
        (80, 220, 255),
    ]
    for i, box in enumerate(boxes):
        x1, y1, x2, y2 = [int(round(v)) for v in box]
        color = colors[i] if colors is not None and i < len(colors) else palette[i % len(palette)]
        cv2.rectangle(canvas, (x1, y1), (x2, y2), color, thickness)
        if labels is not None and i < len(labels):
            text = str(labels[i])
            # 텍스트가 이미지 위쪽 경계 밖으로 잘리지 않도록 최소 y좌표를 16으로 제한합니다.
            tx, ty = max(0, x1), max(16, y1 - 6)
            cv2.putText(
                canvas,
                text,
                (tx, ty),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                1,
                cv2.LINE_AA,
            )
    return canvas

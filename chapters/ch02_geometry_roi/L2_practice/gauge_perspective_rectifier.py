"""기울어진 설비 계기판 이미지를 정면 뷰로 자동 보정하는 CLI 도구."""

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
from shared.viz_utils import save_comparison_grid, save_image


def order_quad_points(pts: np.ndarray) -> np.ndarray:
    """임의 순서의 4꼭짓점을 (TL, TR, BR, BL) 시계 방향으로 정렬합니다."""
    # x+y가 가장 작은 점이 좌상단(TL), 가장 큰 점이 우하단(BR)이며
    # y-x가 가장 작은 점이 우상단(TR), 가장 큰 점이 좌하단(BL)입니다.
    rect = np.zeros((4, 2), dtype=np.float32)
    sums = pts.sum(axis=1)
    diffs = np.diff(pts, axis=1).ravel()
    rect[0] = pts[np.argmin(sums)]  # Top-Left
    rect[2] = pts[np.argmax(sums)]  # Bottom-Right
    rect[1] = pts[np.argmin(diffs)]  # Top-Right
    rect[3] = pts[np.argmax(diffs)]  # Bottom-Left
    return rect


def rectify_perspective(
    img_bgr: np.ndarray,
    corners: np.ndarray,
    out_size: tuple[int, int] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """4꼭짓점 기반 호모그래피 보정을 수행하고 (보정 이미지, H 행렬)을 반환합니다."""
    ordered = order_quad_points(corners.astype(np.float32))
    tl, tr, br, bl = ordered

    if out_size is None:
        w_top = float(np.linalg.norm(tr - tl))
        w_bot = float(np.linalg.norm(br - bl))
        h_left = float(np.linalg.norm(bl - tl))
        h_right = float(np.linalg.norm(br - tr))
        out_w = max(64, int(round(max(w_top, w_bot))))
        out_h = max(64, int(round(max(h_left, h_right))))
    else:
        out_w, out_h = out_size

    dst = np.array(
        [[0, 0], [out_w - 1, 0], [out_w - 1, out_h - 1], [0, out_h - 1]],
        dtype=np.float32,
    )
    h_mat = cv2.getPerspectiveTransform(ordered, dst)
    warped = cv2.warpPerspective(img_bgr, h_mat, (out_w, out_h), flags=cv2.INTER_CUBIC)
    return warped, h_mat


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="계기판 원근 보정기 CLI")
    parser.add_argument(
        "--corners-json",
        type=Path,
        default=SAMPLES_DIR / "gauge_corners.json",
        help="4꼭짓점 좌표 JSON 경로",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=OUTPUT_DIR / "ch02_geometry_roi" / "gauge_rectifier",
        help="결과 저장 디렉터리",
    )
    parser.add_argument("--width", type=int, default=0, help="출력 너비 (0이면 자동 계산)")
    parser.add_argument("--height", type=int, default=0, help="출력 높이 (0이면 자동 계산)")
    return parser.parse_args()


def main() -> None:
    ensure_samples()
    args = parse_args()
    meta = json.loads(args.corners_json.read_text(encoding="utf-8"))
    img_path = args.corners_json.parent / meta["image"]
    img_bgr = cv2.imread(str(img_path), cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise FileNotFoundError(f"이미지를 읽을 수 없습니다: {img_path}")

    corners = np.array(meta["corners_tl_tr_br_bl"], dtype=np.float32)
    out_size = (args.width, args.height) if args.width > 0 and args.height > 0 else None
    rectified, h_mat = rectify_perspective(img_bgr, corners, out_size=out_size)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    out_img = save_image(rectified, args.out_dir / f"{img_path.stem}_rectified.png")
    overlay = img_bgr.copy()
    cv2.polylines(overlay, [order_quad_points(corners).astype(np.int32)], True, (0, 220, 120), 3)

    # det(H)가 0에 가깝지 않은지 출력해 정상적인 원근 변환인지 점검합니다.
    grid_path = save_comparison_grid(
        images=[img_bgr, overlay, rectified],
        titles=[
            "Original Tilted",
            "Detected Quad",
            f"Rectified {rectified.shape[1]}x{rectified.shape[0]}",
        ],
        out_path=args.out_dir / f"{img_path.stem}_rectify_grid.png",
        suptitle="Ch02 L2: Gauge Perspective Rectifier",
        cols=3,
    )
    print(f"[완료] 보정 이미지 저장: {out_img}")
    print(f"[완료] 비교 그리드 저장: {grid_path}")
    print(f"호모그래피 det(H)={float(np.linalg.det(h_mat)):.4f}")


if __name__ == "__main__":
    main()

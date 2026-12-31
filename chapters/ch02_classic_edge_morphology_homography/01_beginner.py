"""ch02 Beginner: Sobel/Laplacian edges, morphology, contours, and DLT homography."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import binary_closing, binary_opening, label, laplace, sobel

from shared.dataset_hub import load_json, load_rgb_image
from shared.env_config import print_report, seed_everything


def _detect_hough_lines(edge_mask: np.ndarray, num_theta: int = 90, vote_threshold: int = 35) -> list[tuple[float, float, int]]:
    """Hesse 표준형 (x cos θ + y sin θ = ρ) 누적 공간 직선 검출."""
    ys, xs = np.where(edge_mask)
    if len(xs) == 0:
        return []
    h, w = edge_mask.shape
    diag = int(np.ceil(np.hypot(h, w)))
    thetas = np.deg2rad(np.linspace(-90.0, 90.0, num_theta, endpoint=False))
    cos_t, sin_t = np.cos(thetas), np.sin(thetas)
    # Vectorized accumulator voting
    rhos = np.round(xs[:, None] * cos_t[None, :] + ys[:, None] * sin_t[None, :]).astype(np.int32) + diag
    acc = np.zeros((2 * diag + 1, num_theta), dtype=np.int32)
    for ti in range(num_theta):
        np.add.at(acc[:, ti], rhos[:, ti], 1)

    # Local peak extraction (5x5 suppression)
    detected: list[tuple[float, float, int]] = []
    work = acc.copy()
    for _ in range(12):
        idx = int(np.argmax(work))
        votes = int(work.flat[idx])
        if votes < vote_threshold:
            break
        ri, ti = divmod(idx, num_theta)
        detected.append((float(ri - diag), float(np.rad2deg(thetas[ti])), votes))
        work[max(0, ri - 8) : ri + 9, max(0, ti - 4) : ti + 5] = 0
    return detected


def _dlt_homography(src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    rows = []
    for (x, y), (u, v) in zip(src, dst):
        rows.append([-x, -y, -1.0, 0.0, 0.0, 0.0, x * u, y * u, u])
        rows.append([0.0, 0.0, 0.0, -x, -y, -1.0, x * v, y * v, v])
    a = np.asarray(rows, dtype=np.float64)
    _, _, vt = np.linalg.svd(a)
    h = vt[-1].reshape(3, 3)
    return h / h[2, 2]


def run_beginner() -> dict:
    seed_everything(42)
    plate = load_rgb_image("data/raw_8bit/defect_plate.png")
    gray = plate.mean(axis=2).astype(np.float32)

    sobel_mag = np.hypot(sobel(gray, axis=1), sobel(gray, axis=0))
    lap_mag = np.abs(laplace(gray))

    binary = gray > 120.0
    cleaned = binary_closing(binary_opening(binary, np.ones((3, 3))), np.ones((3, 3)))
    labeled, num_components = label(cleaned)

    meta = load_json("data/annotations/nameplate_corners.json")
    src = np.asarray(meta["src_front_corners_xy"], dtype=np.float64)
    dst = np.asarray(meta["dst_tilted_corners_xy"], dtype=np.float64)
    h_mat = _dlt_homography(src, dst)
    proj = np.column_stack([src, np.ones(4)]) @ h_mat.T
    proj = proj[:, :2] / proj[:, 2:3]
    reproj_err = float(np.linalg.norm(proj - dst, axis=1).mean())

    # Legacy data/images/lines.png + Hesse (rho, theta) Hough Transform 직선 검출
    lines_img = load_rgb_image("data/images/lines.png")
    lines_gray = lines_img.mean(axis=2).astype(np.float32)
    line_edges = np.hypot(sobel(lines_gray, axis=1), sobel(lines_gray, axis=0)) > 60.0
    hough_lines = _detect_hough_lines(line_edges, num_theta=90, vote_threshold=35)

    return {
        "mode": "beginner",
        "source_image": "data/raw_8bit/defect_plate.png",
        "hough_lines_image": "data/images/lines.png",
        "hough_detected_lines": int(len(hough_lines)),
        "sobel_edge_pixels": int((sobel_mag > 80.0).sum()),
        "laplacian_edge_pixels": int((lap_mag > 40.0).sum()),
        "raw_fg_pixels": int(binary.sum()),
        "cleaned_fg_pixels": int(cleaned.sum()),
        "contour_components": int(num_components),
        "homography_reproj_err": round(reproj_err, 6),
    }


if __name__ == "__main__":
    print_report("ch02 Beginner", run_beginner())

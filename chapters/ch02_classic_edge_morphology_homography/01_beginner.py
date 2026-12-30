"""ch02 Beginner: Sobel edge detection, binary morphology, and simple homography warp."""

from __future__ import annotations

import numpy as np
from scipy.ndimage import binary_closing, binary_opening, sobel

from shared.env_config import print_report, seed_everything


def _make_rect_scene(size: int = 64) -> np.ndarray:
    img = np.zeros((size, size), dtype=np.float32)
    img[16:48, 16:48] = 220.0
    # Add tiny pinhole noise inside the square
    img[30, 30] = 0.0
    img[5, 5] = 255.0
    return img


def _compute_homography_dlt(src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    rows = []
    for (x, y), (u, v) in zip(src, dst):
        rows.append([-x, -y, -1, 0, 0, 0, x * u, y * u, u])
        rows.append([0, 0, 0, -x, -y, -1, x * v, y * v, v])
    a = np.asarray(rows, dtype=np.float64)
    _, _, vt = np.linalg.svd(a)
    h = vt[-1].reshape(3, 3)
    return h / h[2, 2]


def run_beginner() -> dict:
    seed_everything(42)
    img = _make_rect_scene()
    gx = sobel(img, axis=1)
    gy = sobel(img, axis=0)
    mag = np.hypot(gx, gy)
    edges = mag > 80.0

    binary = img > 100.0
    opened = binary_opening(binary, structure=np.ones((3, 3)))
    closed = binary_closing(opened, structure=np.ones((3, 3)))

    src = np.array([[0, 0], [10, 0], [10, 10], [0, 10]], dtype=np.float64)
    dst = np.array([[2, 1], [12, 2], [11, 12], [1, 11]], dtype=np.float64)
    h_mat = _compute_homography_dlt(src, dst)
    proj = np.column_stack([src, np.ones(4)]) @ h_mat.T
    proj = proj[:, :2] / proj[:, 2:3]
    reproj_err = float(np.linalg.norm(proj - dst, axis=1).mean())

    return {
        "mode": "beginner",
        "edge_pixels": int(edges.sum()),
        "raw_fg_pixels": int(binary.sum()),
        "cleaned_fg_pixels": int(closed.sum()),
        "homography_reproj_err": round(reproj_err, 6),
    }


if __name__ == "__main__":
    print_report("ch02 Beginner", run_beginner())

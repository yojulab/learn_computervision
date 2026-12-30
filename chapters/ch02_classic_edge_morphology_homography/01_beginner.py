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

    return {
        "mode": "beginner",
        "source_image": "data/raw_8bit/defect_plate.png",
        "sobel_edge_pixels": int((sobel_mag > 80.0).sum()),
        "laplacian_edge_pixels": int((lap_mag > 40.0).sum()),
        "raw_fg_pixels": int(binary.sum()),
        "cleaned_fg_pixels": int(cleaned.sum()),
        "contour_components": int(num_components),
        "homography_reproj_err": round(reproj_err, 6),
    }


if __name__ == "__main__":
    print_report("ch02 Beginner", run_beginner())

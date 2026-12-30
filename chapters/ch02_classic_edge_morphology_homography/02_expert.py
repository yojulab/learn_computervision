"""ch02 Expert: Canny (NMS + Hysteresis), Morphology ops, and DLT+RANSAC Homography."""

from __future__ import annotations

import numpy as np
from pydantic import BaseModel, Field
from scipy.ndimage import (
    binary_closing,
    binary_dilation,
    binary_erosion,
    binary_opening,
    gaussian_filter,
    map_coordinates,
    sobel,
)

from shared.env_config import measure_latency, print_report, seed_everything


class GeometryConfig(BaseModel):
    seed: int = 42
    size: int = Field(default=80, ge=32, le=256)
    canny_low: float = Field(default=0.12, gt=0.0, lt=1.0)
    canny_high: float = Field(default=0.30, gt=0.0, lt=1.0)
    ransac_iters: int = Field(default=200, ge=20)
    ransac_thresh: float = Field(default=1.5, gt=0.0)
    outlier_ratio: float = Field(default=0.25, ge=0.0, lt=0.6)


def canny_edge_detector(gray: np.ndarray, low_ratio: float, high_ratio: float) -> np.ndarray:
    smooth = gaussian_filter(gray.astype(np.float32), sigma=1.2)
    gx = sobel(smooth, axis=1)
    gy = sobel(smooth, axis=0)
    mag = np.hypot(gx, gy)
    angle = np.rad2deg(np.arctan2(gy, gx)) % 180.0

    h, w = mag.shape
    nms = np.zeros_like(mag)
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            a = angle[y, x]
            if (0 <= a < 22.5) or (157.5 <= a <= 180):
                q, r = mag[y, x + 1], mag[y, x - 1]
            elif 22.5 <= a < 67.5:
                q, r = mag[y + 1, x - 1], mag[y - 1, x + 1]
            elif 67.5 <= a < 112.5:
                q, r = mag[y + 1, x], mag[y - 1, x]
            else:
                q, r = mag[y - 1, x - 1], mag[y + 1, x + 1]
            if mag[y, x] >= q and mag[y, x] >= r:
                nms[y, x] = mag[y, x]

    high = float(nms.max()) * high_ratio
    low = float(nms.max()) * low_ratio
    strong = nms >= high
    weak = (nms >= low) & ~strong

    # Iterative hysteresis linking
    edges = strong.copy()
    changed = True
    while changed:
        dil = binary_dilation(edges, structure=np.ones((3, 3)))
        new_edges = edges | (weak & dil)
        changed = bool(np.any(new_edges != edges))
        edges = new_edges
    return edges


def dlt_homography(src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    """Normalized Direct Linear Transform for homography estimation."""
    def _norm(pts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        mean = pts.mean(axis=0)
        std = float(np.sqrt(np.mean(np.sum((pts - mean) ** 2, axis=1))))
        scale = np.sqrt(2.0) / max(std, 1e-8)
        t = np.array(
            [[scale, 0.0, -scale * mean[0]], [0.0, scale, -scale * mean[1]], [0.0, 0.0, 1.0]],
            dtype=np.float64,
        )
        hom = np.column_stack([pts, np.ones(len(pts))]) @ t.T
        return hom[:, :2], t

    src_n, t_src = _norm(src)
    dst_n, t_dst = _norm(dst)
    a = np.zeros((2 * len(src), 9), dtype=np.float64)
    for i, ((x, y), (u, v)) in enumerate(zip(src_n, dst_n)):
        a[2 * i] = [-x, -y, -1.0, 0.0, 0.0, 0.0, u * x, u * y, u]
        a[2 * i + 1] = [0.0, 0.0, 0.0, -x, -y, -1.0, v * x, v * y, v]
    _, _, vt = np.linalg.svd(a)
    h_n = vt[-1].reshape(3, 3)
    h = np.linalg.inv(t_dst) @ h_n @ t_src
    return h / (h[2, 2] if abs(h[2, 2]) > 1e-12 else 1.0)


def project_points(h: np.ndarray, pts: np.ndarray) -> np.ndarray:
    hom = np.column_stack([pts, np.ones(len(pts))]) @ h.T
    denom = np.where(np.abs(hom[:, 2:3]) < 1e-8, 1e-8, hom[:, 2:3])
    return hom[:, :2] / denom


def ransac_homography(
    src: np.ndarray, dst: np.ndarray, iters: int, thresh: float, seed: int
) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    n = len(src)
    best_inliers = np.zeros(n, dtype=bool)
    best_h = np.eye(3)

    for _ in range(iters):
        idx = rng.choice(n, size=4, replace=False)
        h_cand = dlt_homography(src[idx], dst[idx])
        if not np.all(np.isfinite(h_cand)):
            continue
        errs = np.linalg.norm(project_points(h_cand, src) - dst, axis=1)
        inliers = errs < thresh
        if int(inliers.sum()) > int(best_inliers.sum()):
            best_inliers = inliers
            best_h = h_cand

    if int(best_inliers.sum()) >= 4:
        best_h = dlt_homography(src[best_inliers], dst[best_inliers])
    return best_h, best_inliers


def warp_perspective(img: np.ndarray, h: np.ndarray) -> np.ndarray:
    h_inv = np.linalg.inv(h)
    rows, cols = img.shape
    yy, xx = np.mgrid[0:rows, 0:cols]
    coords = np.stack([xx.ravel(), yy.ravel(), np.ones(rows * cols)], axis=0)
    src = h_inv @ coords
    sx = (src[0] / np.where(np.abs(src[2]) < 1e-8, 1e-8, src[2])).reshape(rows, cols)
    sy = (src[1] / np.where(np.abs(src[2]) < 1e-8, 1e-8, src[2])).reshape(rows, cols)
    return map_coordinates(img, [sy, sx], order=1, mode="constant", cval=0.0)


def run_expert(config: GeometryConfig | None = None) -> dict:
    cfg = config or GeometryConfig()
    seed_everything(cfg.seed)
    rng = np.random.default_rng(cfg.seed)
    with measure_latency() as timer:
        scene = np.zeros((cfg.size, cfg.size), dtype=np.float32)
        s0, s1 = cfg.size // 5, (cfg.size * 4) // 5
        scene[s0:s1, s0:s1] = 220.0
        scene[cfg.size // 2, cfg.size // 2] = 0.0
        scene[2, 2] = 255.0

        canny = canny_edge_detector(scene, cfg.canny_low, cfg.canny_high)
        raw_bin = scene > 100.0
        struct = np.ones((3, 3), dtype=bool)
        eroded = binary_erosion(raw_bin, structure=struct)
        dilated = binary_dilation(raw_bin, structure=struct)
        opened = binary_opening(raw_bin, structure=struct)
        closed = binary_closing(opened, structure=struct)

        # True projective transform + outliers
        h_true = np.array([[1.05, 0.08, 4.0], [-0.04, 0.98, 3.0], [0.0005, -0.0003, 1.0]])
        src = rng.uniform(5.0, cfg.size - 5.0, size=(40, 2))
        dst = project_points(h_true, src) + rng.normal(0.0, 0.25, size=(40, 2))
        n_outliers = int(len(src) * cfg.outlier_ratio)
        dst[:n_outliers] += rng.uniform(15.0, 35.0, size=(n_outliers, 2))

        h_est, inliers = ransac_homography(src, dst, cfg.ransac_iters, cfg.ransac_thresh, cfg.seed)
        inlier_err = float(np.linalg.norm(project_points(h_est, src[n_outliers:]) - dst[n_outliers:], axis=1).mean())
        warped = warp_perspective(scene, h_est)

    return {
        "mode": "expert",
        "canny_edge_pixels": int(canny.sum()),
        "morph_counts": {
            "raw": int(raw_bin.sum()),
            "eroded": int(eroded.sum()),
            "dilated": int(dilated.sum()),
            "opened": int(opened.sum()),
            "closed": int(closed.sum()),
        },
        "ransac_inliers": int(inliers.sum()),
        "ransac_total": len(src),
        "inlier_reproj_err": round(inlier_err, 4),
        "warped_nonzero_ratio": round(float((warped > 50.0).mean()), 4),
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch02 Expert", run_expert())

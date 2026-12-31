"""ch02 Expert: Canny, Morphology, Contour stats, radial undistort, ORB-style match & RANSAC."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from pydantic import BaseModel, Field
from scipy.ndimage import (
    binary_closing,
    binary_dilation,
    binary_erosion,
    binary_opening,
    gaussian_filter,
    label,
    laplace,
    map_coordinates,
    maximum_filter,
    sobel,
)

from shared.cv_backend import backend_name, save_comparison_grid
from shared.dataset_hub import load_json, load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


class GeometryConfig(BaseModel):
    seed: int = 42
    canny_low: float = Field(default=0.12, gt=0.0, lt=1.0)
    canny_high: float = Field(default=0.28, gt=0.0, lt=1.0)
    min_contour_area: int = Field(default=20, ge=1)
    ransac_iters: int = Field(default=250, ge=30)
    ransac_thresh: float = Field(default=1.5, gt=0.0)
    radial_k1: float = -0.04


def canny_edge_detector(gray: np.ndarray, low_ratio: float, high_ratio: float) -> np.ndarray:
    smooth = gaussian_filter(gray.astype(np.float32), sigma=1.1)
    gx, gy = sobel(smooth, axis=1), sobel(smooth, axis=0)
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
    edges = nms >= high
    weak = (nms >= low) & ~edges
    while True:
        grown = edges | (weak & binary_dilation(edges, np.ones((3, 3))))
        if np.array_equal(grown, edges):
            break
        edges = grown
    return edges


def extract_contour_features(mask: np.ndarray, min_area: int) -> list[dict]:
    """Extract connected-component contour area, perimeter, bbox, and circularity."""
    labeled, n = label(mask)
    items = []
    for cid in range(1, n + 1):
        comp = labeled == cid
        area = int(comp.sum())
        if area < min_area:
            continue
        ys, xs = np.where(comp)
        boundary = comp & ~binary_erosion(comp, structure=np.ones((3, 3)))
        perim = float(max(int(boundary.sum()), 1))
        circ = float(4.0 * np.pi * area / (perim * perim))
        items.append(
            {
                "id": cid,
                "area": area,
                "perimeter": round(perim, 2),
                "bbox_xyxy": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                "circularity": round(min(circ, 1.0), 4),
            }
        )
    return sorted(items, key=lambda d: d["area"], reverse=True)


def radial_undistort(gray: np.ndarray, k1: float = -0.04) -> np.ndarray:
    """Brown-Conrady first-order radial lens distortion correction."""
    h, w = gray.shape
    cy, cx = (h - 1) * 0.5, (w - 1) * 0.5
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = (xx - cx) / max(cx, 1.0)
    yn = (yy - cy) / max(cy, 1.0)
    r2 = xn * xn + yn * yn
    factor = 1.0 + k1 * r2
    src_x = xn * factor * cx + cx
    src_y = yn * factor * cy + cy
    return map_coordinates(gray.astype(np.float32), [src_y, src_x], order=1, mode="nearest")


def detect_harris_and_brief(gray: np.ndarray, max_kpts: int = 32, seed: int = 42) -> tuple[np.ndarray, np.ndarray]:
    """Detect Harris corners and compute compact 64-bit BRIEF-style binary descriptors."""
    ix = sobel(gray.astype(np.float32), axis=1)
    iy = sobel(gray.astype(np.float32), axis=0)
    sxx = gaussian_filter(ix * ix, sigma=1.2)
    syy = gaussian_filter(iy * iy, sigma=1.2)
    sxy = gaussian_filter(ix * iy, sigma=1.2)
    resp = (sxx * syy - sxy * sxy) - 0.04 * (sxx + syy) ** 2

    border = 6
    mask = np.zeros_like(resp, dtype=bool)
    mask[border:-border, border:-border] = True
    peaks = (resp == maximum_filter(resp, size=5)) & (resp > 0.01 * float(resp.max())) & mask
    ys, xs = np.where(peaks)
    scores = resp[ys, xs]
    order = np.argsort(scores)[::-1][:max_kpts]
    kpts = np.column_stack([xs[order], ys[order]]).astype(np.float64)

    rng = np.random.default_rng(seed)
    pairs = rng.integers(-5, 6, size=(64, 4))
    smooth = gaussian_filter(gray.astype(np.float32), sigma=1.0)
    descs = np.zeros((len(kpts), 64), dtype=np.uint8)
    for i, (x, y) in enumerate(kpts.astype(int)):
        p1 = smooth[y + pairs[:, 1], x + pairs[:, 0]]
        p2 = smooth[y + pairs[:, 3], x + pairs[:, 2]]
        descs[i] = (p1 < p2).astype(np.uint8)
    return kpts, descs


def match_hamming_ratio(desc1: np.ndarray, desc2: np.ndarray, ratio: float = 0.85) -> list[tuple[int, int]]:
    matches: list[tuple[int, int]] = []
    if len(desc1) == 0 or len(desc2) < 2:
        return matches
    for i, d in enumerate(desc1):
        dist = np.sum(desc2 != d, axis=1)
        idx = np.argsort(dist)
        if dist[idx[0]] < ratio * max(float(dist[idx[1]]), 1.0):
            matches.append((i, int(idx[0])))
    return matches


def dlt_homography(src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    def _norm(pts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        mean = pts.mean(axis=0)
        std = float(np.sqrt(np.mean(np.sum((pts - mean) ** 2, axis=1))))
        scale = np.sqrt(2.0) / max(std, 1e-8)
        t = np.array([[scale, 0, -scale * mean[0]], [0, scale, -scale * mean[1]], [0, 0, 1]], dtype=np.float64)
        hom = np.column_stack([pts, np.ones(len(pts))]) @ t.T
        return hom[:, :2], t

    sn, ts = _norm(src)
    dn, td = _norm(dst)
    a = np.zeros((2 * len(src), 9), dtype=np.float64)
    for i, ((x, y), (u, v)) in enumerate(zip(sn, dn)):
        a[2 * i] = [-x, -y, -1, 0, 0, 0, u * x, u * y, u]
        a[2 * i + 1] = [0, 0, 0, -x, -y, -1, v * x, v * y, v]
    _, _, vt = np.linalg.svd(a)
    h = np.linalg.inv(td) @ vt[-1].reshape(3, 3) @ ts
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
        hc = dlt_homography(src[idx], dst[idx])
        if not np.all(np.isfinite(hc)):
            continue
        inliers = np.linalg.norm(project_points(hc, src) - dst, axis=1) < thresh
        if int(inliers.sum()) > int(best_inliers.sum()):
            best_inliers, best_h = inliers, hc
    if int(best_inliers.sum()) >= 4:
        best_h = dlt_homography(src[best_inliers], dst[best_inliers])
    return best_h, best_inliers


def warp_rgb(rgb: np.ndarray, h_src_to_dst: np.ndarray) -> np.ndarray:
    oh, ow, ch = rgb.shape
    h_inv = np.linalg.inv(h_src_to_dst)
    yy, xx = np.mgrid[0:oh, 0:ow]
    coords = np.stack([xx.ravel(), yy.ravel(), np.ones(oh * ow)], axis=0)
    src = h_inv @ coords
    sx = (src[0] / np.where(np.abs(src[2]) < 1e-8, 1e-8, src[2])).reshape(oh, ow)
    sy = (src[1] / np.where(np.abs(src[2]) < 1e-8, 1e-8, src[2])).reshape(oh, ow)
    out = np.zeros_like(rgb, dtype=np.float32)
    for c in range(ch):
        out[..., c] = map_coordinates(rgb[..., c], [sy, sx], order=1, mode="constant", cval=0.0)
    return np.clip(out, 0, 255).astype(np.uint8)


def run_expert(config: GeometryConfig | None = None) -> dict:
    cfg = config or GeometryConfig()
    seed_everything(cfg.seed)
    with measure_latency() as timer:
        plate = load_rgb_image("data/raw_8bit/defect_plate.png")
        gray = plate.mean(axis=2).astype(np.float32)
        lap = np.abs(laplace(gray))
        canny = canny_edge_detector(gray, cfg.canny_low, cfg.canny_high)

        raw_bin = gray > 120.0
        st = np.ones((3, 3), dtype=bool)
        eroded = binary_erosion(raw_bin, st)
        dilated = binary_dilation(raw_bin, st)
        opened = binary_opening(raw_bin, st)
        closed = binary_closing(opened, st)
        contours = extract_contour_features(closed, cfg.min_contour_area)

        # Undistort + Harris/BRIEF descriptor matching on tilted nameplate
        tilted = load_rgb_image("data/raw_8bit/tilted_nameplate.png")
        tilted_g = tilted.mean(axis=2).astype(np.float32)
        undistorted_g = radial_undistort(tilted_g, k1=cfg.radial_k1)
        meta = load_json("data/annotations/nameplate_corners.json")
        src_c = np.asarray(meta["src_front_corners_xy"], dtype=np.float64)
        dst_c = np.asarray(meta["dst_tilted_corners_xy"], dtype=np.float64)
        h_tilted_to_front = dlt_homography(dst_c, src_c)
        rectified = warp_rgb(tilted, h_tilted_to_front)

        kp1, d1 = detect_harris_and_brief(tilted_g, seed=cfg.seed)
        kp2, d2 = detect_harris_and_brief(rectified.mean(axis=2), seed=cfg.seed)
        brief_matches = match_hamming_ratio(d1, d2)

        # RANSAC robustness check with 25% injected outliers
        rng = np.random.default_rng(cfg.seed)
        pts_src = rng.uniform(10.0, 120.0, size=(40, 2))
        pts_dst = project_points(h_tilted_to_front, pts_src) + rng.normal(0.0, 0.25, size=(40, 2))
        pts_dst[:10] += rng.uniform(18.0, 32.0, size=(10, 2))
        h_est, inliers = ransac_homography(pts_src, pts_dst, cfg.ransac_iters, cfg.ransac_thresh, cfg.seed)
        inlier_err = float(np.linalg.norm(project_points(h_est, pts_src[10:]) - pts_dst[10:], axis=1).mean())

        # Legacy data/images/lines.png + Hesse (rho, theta) Hough straight-line detection
        lines_img = load_rgb_image("data/images/lines.png")
        lines_gray = lines_img.mean(axis=2).astype(np.float32)
        lines_edge = canny_edge_detector(lines_gray, cfg.canny_low, cfg.canny_high)
        ys_l, xs_l = np.where(lines_edge)
        diag = int(np.ceil(np.hypot(*lines_gray.shape)))
        thetas = np.deg2rad(np.linspace(-90.0, 90.0, 120, endpoint=False))
        acc = np.zeros((2 * diag + 1, len(thetas)), dtype=np.int32)
        if len(xs_l) > 0:
            rhos = np.round(xs_l[:, None] * np.cos(thetas)[None, :] + ys_l[:, None] * np.sin(thetas)[None, :]).astype(np.int32) + diag
            for ti in range(len(thetas)):
                np.add.at(acc[:, ti], rhos[:, ti], 1)
        hough_thresh = max(18, int(acc.max() * 0.45)) if acc.size else 20
        work = acc.copy()
        hough_peaks = 0
        for _ in range(15):
            idx_max = int(np.argmax(work))
            if int(work.flat[idx_max]) < hough_thresh:
                break
            ri, ti = divmod(idx_max, len(thetas))
            hough_peaks += 1
            work[max(0, ri - 8) : ri + 9, max(0, ti - 4) : ti + 5] = 0

        out_path = save_comparison_grid(
            [plate, lap, canny, closed, tilted, rectified],
            ["Defect Plate", "Laplacian", "Canny NMS", "Morph+Contour", "Tilted Plate", "Rectified"],
            "ch02_edge_contour_homography.png",
        )

    return {
        "mode": "expert",
        "backend": backend_name(),
        "hough_lines_image": "data/images/lines.png",
        "hough_detected_lines": hough_peaks,
        "laplacian_edge_pixels": int((lap > 40.0).sum()),
        "canny_edge_pixels": int(canny.sum()),
        "morph_counts": {
            "raw": int(raw_bin.sum()),
            "eroded": int(eroded.sum()),
            "dilated": int(dilated.sum()),
            "opened": int(opened.sum()),
            "closed": int(closed.sum()),
        },
        "contour_count": len(contours),
        "largest_contour": contours[0] if contours else None,
        "harris_keypoints": [len(kp1), len(kp2)],
        "brief_ratio_matches": len(brief_matches),
        "undistort_mean_diff": round(float(np.mean(np.abs(undistorted_g - tilted_g))), 3),
        "ransac_inliers": int(inliers.sum()),
        "ransac_total": len(pts_src),
        "inlier_reproj_err": round(inlier_err, 4),
        "saved_preview": str(out_path.relative_to(_REPO_ROOT)),
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch02 Expert", run_expert())

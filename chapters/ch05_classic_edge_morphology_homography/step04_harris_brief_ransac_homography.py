"""ch02 Step 04: 방사 왜곡 보정, Harris+BRIEF 해밍 매칭 및 정규화 DLT + RANSAC 호모그래피.

기능 목적:
    1. 기울어진 장비 명판 영상(`tilted_nameplate.png`)에 Brown-Conrady 1차 방사 왜곡 보정을 적용합니다.
    2. `nameplate_corners.json`의 대응 꼭짓점으로 정규화 DLT 호모그래피를 구해 정면 보정 영상을 생성합니다.
    3. 원본 기울어진 명판과 정면 보정 명판에서 Harris 코너 + 64-bit BRIEF 이진 서술자를 추출하고
       Lowe's Ratio Test 기반 해밍 거리 매칭을 수행합니다.
    4. 25%(40개 중 10개)의 강한 이상치(Outlier)를 주입한 대응점 집합에서 RANSAC 호모그래피가
       이상치를 걸러내고 정상점(Inlier)만으로 낮은 재투영 오차를 복원함을 검증합니다.

핵심 수식/원리:
    - Brown-Conrady 1차 방사 왜곡: r^2 = x_n^2 + y_n^2,  x_src = x_n(1 + k_1 r^2)c_x + c_x
    - Harris 코너 응답: R = det(M) - k · (trace(M))^2  (k = 0.04)
    - 정규화 DLT(Hartley Normalization): 점군 평균을 원점, 평균 거리를 √2로 정규화해 SVD 수치 안정성 확보
    - RANSAC: 매 반복 무작위 4점 최소 샘플로 H 추정 → 오차 < thresh 인 Inlier 최대 집합으로 재추정

기존 코드와의 연결점:
    - `02_expert.py`의 `radial_undistort()`, `detect_harris_and_brief()`, `match_hamming_ratio()`,
      `dlt_homography()`, `ransac_homography()`, `warp_rgb()`를 기하 정합 전담 스크립트로 분리했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter, sobel

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_json, load_rgb_image
from shared.env_config import print_report, seed_everything


def radial_undistort(gray: np.ndarray, k1: float = -0.04) -> np.ndarray:
    """Brown-Conrady 1차 방사 왜곡 계수(k1)를 이용해 영상 외곽 왜곡을 보정합니다."""
    h, w = gray.shape
    cy, cx = (h - 1) * 0.5, (w - 1) * 0.5
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = (xx - cx) / max(cx, 1.0)
    yn = (yy - cy) / max(cy, 1.0)
    factor = 1.0 + k1 * (xn * xn + yn * yn)
    src_x = xn * factor * cx + cx
    src_y = yn * factor * cy + cy
    return map_coordinates(gray.astype(np.float32), [src_y, src_x], order=1, mode="nearest")


def detect_harris_and_brief(gray: np.ndarray, max_kpts: int = 32, seed: int = 42) -> tuple[np.ndarray, np.ndarray]:
    """Harris 코너를 검출하고 64쌍 밝기 비교 기반 64-bit BRIEF 이진 서술자를 생성합니다."""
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
    order = np.argsort(resp[ys, xs])[::-1][:max_kpts]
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
    """Lowe's Ratio Test(1순위/2순위 해밍 거리 비율)로 모호한 대응점을 제거합니다."""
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
    """Hartley 좌표 정규화를 적용한 Normalized DLT 호모그래피를 계산합니다."""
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
    src: np.ndarray, dst: np.ndarray, iters: int = 250, thresh: float = 1.5, seed: int = 42
) -> tuple[np.ndarray, np.ndarray]:
    """RANSAC으로 이상치를 배제하고 최대 정상점(Inlier) 집합 기반 호모그래피를 재추정합니다."""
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


def run_step() -> dict:
    """ch02 Step 04 독립 실습을 실행하고 왜곡 보정·특징 매칭·RANSAC 지표를 반환합니다."""
    seed = seed_everything(42)

    # [1단계] 기울어진 명판 로드 및 Brown-Conrady 방사 왜곡 보정
    tilted = load_rgb_image("data/raw_8bit/tilted_nameplate.png")
    tilted_g = tilted.mean(axis=2).astype(np.float32)
    undistorted_g = radial_undistort(tilted_g, k1=-0.04)

    # [2단계] 코너 어노테이션 기반 DLT 호모그래피 정면 워핑
    meta = load_json("data/annotations/nameplate_corners.json")
    src_front = np.asarray(meta["src_front_corners_xy"], dtype=np.float64)
    dst_tilted = np.asarray(meta["dst_tilted_corners_xy"], dtype=np.float64)
    h_tilted_to_front = dlt_homography(dst_tilted, src_front)
    rectified = warp_rgb(tilted, h_tilted_to_front)
    corner_reproj_err = float(np.linalg.norm(project_points(h_tilted_to_front, dst_tilted) - src_front, axis=1).mean())

    # [3단계] Harris 코너 검출 + 64-bit BRIEF 해밍 비율 매칭
    kp1, d1 = detect_harris_and_brief(tilted_g, max_kpts=32, seed=seed)
    kp2, d2 = detect_harris_and_brief(rectified.mean(axis=2), max_kpts=32, seed=seed)
    brief_matches = match_hamming_ratio(d1, d2, ratio=0.85)

    # [4단계] 25% 이상치(40개 중 10개) 환경에서 정규화 DLT + RANSAC 견고성 검증
    rng = np.random.default_rng(seed)
    pts_src = rng.uniform(10.0, 120.0, size=(40, 2))
    pts_dst = project_points(h_tilted_to_front, pts_src) + rng.normal(0.0, 0.25, size=(40, 2))
    pts_dst[:10] += rng.uniform(18.0, 32.0, size=(10, 2))  # 25% outlier injection

    h_naive_all = dlt_homography(pts_src, pts_dst)
    naive_inlier_err = float(np.linalg.norm(project_points(h_naive_all, pts_src[10:]) - pts_dst[10:], axis=1).mean())

    h_ransac, inliers = ransac_homography(pts_src, pts_dst, iters=250, thresh=1.5, seed=seed)
    ransac_inlier_err = float(np.linalg.norm(project_points(h_ransac, pts_src[10:]) - pts_dst[10:], axis=1).mean())

    # [5단계] Harris 코너·정면 워핑·BRIEF 매칭·RANSAC 오차 다중 패널 시각화 저장
    def _draw_kps(rgb_arr: np.ndarray, kpts: np.ndarray, color: tuple[int, int, int]) -> np.ndarray:
        pil = Image.fromarray(rgb_arr.copy())
        drw = ImageDraw.Draw(pil)
        for x, y in kpts:
            drw.ellipse([x - 2, y - 2, x + 2, y + 2], outline=color, width=1)
        return np.asarray(pil, dtype=np.uint8)

    tilted_kp_vis = _draw_kps(tilted, kp1, (255, 80, 80))
    rect_kp_vis = _draw_kps(rectified, kp2, (80, 255, 120))
    w_img = tilted.shape[1]
    match_canvas = Image.fromarray(np.hstack([tilted, rectified]))
    m_draw = ImageDraw.Draw(match_canvas)
    for i1, i2 in brief_matches[:16]:
        x1, y1 = float(kp1[i1, 0]), float(kp1[i1, 1])
        x2, y2 = float(kp2[i2, 0]) + w_img, float(kp2[i2, 1])
        m_draw.line([(x1, y1), (x2, y2)], fill=(0, 230, 255), width=1)
    match_vis = np.asarray(match_canvas, dtype=np.uint8)

    out_path = plot_and_show_panels(
        [
            {"title": f"1. Tilted + Harris ({len(kp1)})", "image": tilted_kp_vis},
            {"title": "2. Radial Undistorted", "image": undistorted_g, "cmap": "gray"},
            {"title": f"3. DLT Rectified ({len(kp2)} kps)", "image": rect_kp_vis},
            {"title": f"4. BRIEF Matches ({len(brief_matches)})", "image": match_vis},
            {
                "title": "5. Inlier Err: Naive vs RANSAC",
                "x": ["Naive DLT", "RANSAC"],
                "y": [naive_inlier_err, ransac_inlier_err],
                "kind": "bar",
            },
        ],
        out_name="ch05_step04_harris_ransac.png",
        suptitle="ch05 Step 04: Radial Undistort, Harris+BRIEF & RANSAC Homography",
    )

    return {
        "step": "step04_harris_brief_ransac_homography",
        "feature": "Radial undistort, Harris+BRIEF Hamming match, Normalized DLT + RANSAC homography",
        "source_image": "data/raw_8bit/tilted_nameplate.png",
        "undistort_mean_diff": round(float(np.mean(np.abs(undistorted_g - tilted_g))), 3),
        "corner_dlt_reproj_err": round(corner_reproj_err, 6),
        "harris_keypoints": [len(kp1), len(kp2)],
        "brief_ratio_matches": len(brief_matches),
        "ransac_total_points": len(pts_src),
        "ransac_outlier_count": 10,
        "ransac_inliers": int(inliers.sum()),
        "naive_dlt_inlier_err_with_outliers": round(naive_inlier_err, 4),
        "ransac_inlier_reproj_err": round(ransac_inlier_err, 4),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch02 Step 04: Harris+BRIEF & RANSAC Homography", run_step())

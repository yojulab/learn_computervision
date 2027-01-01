"""ch02 Step 03: Hesse 표준형 기반 허프 직선 변환(Hough Line Transform) 누적 투표 검출.

기능 목적:
    1. 직선 기하 도식 영상(`data/images/lines.png`)에서 Sobel 에지 마스크를 추출합니다.
    2. 모든 에지 픽셀 `(x, y)`가 Hesse 직선 방정식 `ρ = x cos θ + y sin θ`을 만족하는
       `(ρ, θ)` 파라미터 공간(Accumulator Array)에 투표(Voting)를 누적합니다.
    3. 누적 공간에서 국소 비최대 억제(NMS)를 적용하며 피크(Peak)를 탐색해 주요 직선 후보를 검출합니다.

핵심 수식/원리:
    - 직교 좌표계 `y = mx + b`는 수직선에서 기울기 `m → ∞`로 발산하므로,
      수직선도 유한 범위로 표현 가능한 Hesse 표준형 `x cos θ + y sin θ = ρ`를 사용합니다.
    - θ ∈ [-90°, 90°), ρ ∈ [-D, +D] (D = √(H^2 + W^2)) 격자에 에지 점마다 사인곡선을 누적합니다.

기존 코드와의 연결점:
    - `01_beginner.py`의 `_detect_hough_lines()`와 `02_expert.py`의 `lines.png` 누적 배열 피크 탐색을
      독립 실행 가능한 직선 검출 실습으로 분리했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import sobel

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def hough_transform_lines(
    edge_mask: np.ndarray, num_theta: int = 120, min_vote_ratio: float = 0.40, max_lines: int = 15
) -> tuple[np.ndarray, int, list[dict[str, float | int]]]:
    """Hesse 표준형 누적 배열을 구성하고 NMS 피크 탐색으로 직선 (rho, theta_deg, votes)을 검출합니다."""
    ys, xs = np.where(edge_mask)
    h, w = edge_mask.shape
    diag = int(np.ceil(np.hypot(h, w)))
    thetas = np.deg2rad(np.linspace(-90.0, 90.0, num_theta, endpoint=False))
    acc = np.zeros((2 * diag + 1, num_theta), dtype=np.int32)

    if len(xs) > 0:
        cos_t, sin_t = np.cos(thetas), np.sin(thetas)
        rhos = np.round(xs[:, None] * cos_t[None, :] + ys[:, None] * sin_t[None, :]).astype(np.int32) + diag
        for ti in range(num_theta):
            np.add.at(acc[:, ti], rhos[:, ti], 1)

    max_votes = int(acc.max()) if acc.size else 0
    vote_threshold = max(20, int(max_votes * min_vote_ratio))

    work = acc.copy()
    detected: list[dict[str, float | int]] = []
    for _ in range(max_lines):
        idx = int(np.argmax(work))
        votes = int(work.flat[idx])
        if votes < vote_threshold:
            break
        ri, ti = divmod(idx, num_theta)
        detected.append(
            {
                "rho_px": round(float(ri - diag), 2),
                "theta_deg": round(float(np.rad2deg(thetas[ti])), 2),
                "votes": votes,
            }
        )
        # 피크 주변 (ρ±8, θ±4) 비최대 억제로 동일 직선 중복 검출 방지
        work[max(0, ri - 8) : ri + 9, max(0, ti - 4) : ti + 5] = 0

    return acc, vote_threshold, detected


def run_step() -> dict:
    """ch02 Step 03 독립 실습을 실행하고 허프 누적 공간 및 검출 직선 통계를 반환합니다."""
    seed_everything(42)

    # [1단계] 직선 샘플 영상 로드 및 Sobel 에지 마스크 생성
    lines_img = load_rgb_image("data/images/lines.png")
    gray = lines_img.mean(axis=2).astype(np.float32)
    edge_mask = np.hypot(sobel(gray, axis=1), sobel(gray, axis=0)) > 60.0

    # [2단계] Hesse 표준형 (ρ, θ) 누적 투표 및 피크 직선 추출
    acc, vote_thresh, detected = hough_transform_lines(edge_mask, num_theta=120, min_vote_ratio=0.40)

    # [3단계] 검출된 직선 (rho, theta)을 원본 영상 위에 오버레이 렌더링
    h, w = lines_img.shape[:2]
    overlay_pil = Image.fromarray(lines_img.copy())
    draw = ImageDraw.Draw(overlay_pil)
    for d in detected:
        rho = float(d["rho_px"])
        theta = np.deg2rad(float(d["theta_deg"]))
        c, s = float(np.cos(theta)), float(np.sin(theta))
        if abs(s) > abs(c):
            pts = [(0.0, (rho - 0.0 * c) / s), (float(w - 1), (rho - float(w - 1) * c) / s)]
        else:
            pts = [((rho - 0.0 * s) / c, 0.0), ((rho - float(h - 1) * s) / c, float(h - 1))]
        draw.line(pts, fill=(255, 64, 64), width=2)
    lines_overlay = np.asarray(overlay_pil, dtype=np.uint8)

    top5 = detected[:5]
    out_path = plot_and_show_panels(
        [
            {"title": "1. Input Lines Image", "image": lines_img},
            {"title": "2. Sobel Edge Mask", "image": edge_mask, "cmap": "gray"},
            {"title": "3. Hough Accumulator (rho, theta)", "image": acc.astype(np.float32), "cmap": "inferno"},
            {"title": f"4. Detected Lines ({len(detected)})", "image": lines_overlay},
            {
                "title": "5. Top Peak Votes",
                "x": [f"L{i+1}" for i in range(len(top5))],
                "y": [int(d["votes"]) for d in top5],
                "kind": "bar",
            },
        ],
        out_name="ch05_step03_hough_lines.png",
        suptitle="ch05 Step 03: Hesse (rho, theta) Hough Straight Line Detection",
    )

    return {
        "step": "step03_hough_straight_lines",
        "feature": "Hesse (rho, theta) Hough Transform accumulator voting & peak extraction",
        "source_image": "data/images/lines.png",
        "image_shape": list(lines_img.shape),
        "edge_pixel_count": int(edge_mask.sum()),
        "accumulator_shape": list(acc.shape),
        "accumulator_max_votes": int(acc.max()) if acc.size else 0,
        "vote_threshold": vote_thresh,
        "hough_detected_lines": len(detected),
        "top_lines": top5,
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch02 Step 03: Hough Straight Line Detection", run_step())

"""ch03 Step 01: 고전 데이터 증강 5종(반전·회전·크롭·Color Jitter·가우시안 노이즈) 변환 및 통계.

기능 목적:
    1. 기하학적 증강 3종(좌우 반전 Horizontal Flip, 15° 회전 Rotate, 중앙 50% 크롭 Center Crop)과
       광학적 증강 2종(밝기·대비 Color Jitter, 가우시안 노이즈 주입)을 PCB 영상에 개별 적용합니다.
    2. 각 변환이 해상도(shape), 평균 밝기(mean), 대비 표준편차(std) 및 원본 대비 변화량(MAE)에
       미치는 영향을 수치로 확인합니다.

핵심 수식/원리:
    - 좌우 반전: I'(y, x) = I(y, W - 1 - x)  (방향성 라벨이 없는 대칭 검사에 유효)
    - 밝기·대비 Jitter: I' = clip( (I - μ) · α_contrast + μ · β_brightness, 0, 255 )
    - 가우시안 노이즈: I' = clip( I + N(0, σ^2), 0, 255 )

기존 코드와의 연결점:
    - `01_beginner.py`의 flip/rotate/crop/jitter/gaussian noise 변환과
      `02_expert.py`의 `apply_classic_augmentations()` 설정 기반 변형을 5종 개별 실습으로 통합했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import rotate

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import ensure_lecture_dataset, load_rgb_image
from shared.env_config import print_report, seed_everything


def _summarize(name: str, arr: np.ndarray, ref: np.ndarray | None = None) -> dict[str, object]:
    stats: dict[str, object] = {
        "name": name,
        "shape": list(arr.shape),
        "mean": round(float(arr.mean()), 3),
        "std": round(float(arr.std()), 3),
    }
    if ref is not None and arr.shape == ref.shape:
        stats["mean_abs_diff_vs_orig"] = round(float(np.mean(np.abs(arr.astype(np.float32) - ref.astype(np.float32)))), 3)
    return stats


def run_step() -> dict:
    """ch03 Step 01 독립 실습을 실행하고 고전 증강 5종의 변환 통계를 반환합니다."""
    seed = seed_everything(42)
    ensure_lecture_dataset()
    rng = np.random.default_rng(seed)

    # [1단계] 기준 RGB PCB 영상 로드
    rgb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    f = rgb.astype(np.float32)
    h, w, _ = rgb.shape

    # [2단계] 기하학적 증강 3종: 좌우 반전, 15도 회전, 중앙 50% 크롭
    flip_h = rgb[:, ::-1, :]
    rot_15 = np.clip(rotate(f, angle=15.0, reshape=False, order=1, mode="nearest"), 0, 255).astype(np.uint8)
    center_crop = rgb[h // 4 : (3 * h) // 4, w // 4 : (3 * w) // 4]

    # [3단계] 광학적 증강 2종: 밝기·대비 Color Jitter, 가우시안 노이즈(sigma=8.0) 주입
    channel_mean = f.mean(axis=(0, 1), keepdims=True)
    color_jitter = np.clip((f - channel_mean) * 1.12 + channel_mean * 1.18, 0, 255).astype(np.uint8)
    gaussian_noisy = np.clip(f + rng.normal(0.0, 8.0, size=rgb.shape), 0, 255).astype(np.uint8)

    variants = [
        _summarize("original", rgb),
        _summarize("flip_horizontal", flip_h, rgb),
        _summarize("rotate_15deg", rot_15, rgb),
        _summarize("center_crop_50pct", center_crop),
        _summarize("color_jitter", color_jitter, rgb),
        _summarize("gaussian_noise_sigma8", gaussian_noisy, rgb),
    ]

    # [4단계] 원본 및 5종 고전 증강 결과 6-패널 비교 시각화 저장
    out_path = plot_and_show_panels(
        [
            {"title": "1. Original PCB", "image": rgb},
            {"title": "2. Horizontal Flip", "image": flip_h},
            {"title": "3. Rotate 15 deg", "image": rot_15},
            {"title": "4. Center Crop (50%)", "image": center_crop},
            {"title": "5. Color Jitter", "image": color_jitter},
            {"title": "6. Gaussian Noise (sigma=8)", "image": gaussian_noisy},
        ],
        out_name="ch06_step01_classic_augmentations.png",
        suptitle="ch06 Step 01: Classic Geometric & Photometric Augmentations",
    )

    return {
        "step": "step01_geometric_photometric_aug",
        "feature": "5 classic augmentations (Flip, Rotate, Crop, Color Jitter, Gaussian Noise)",
        "source_image": "data/raw_8bit/pcb_uneven_light.png",
        "augmentation_count": 5,
        "variant_stats": variants,
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch03 Step 01: Classic Geometric & Photometric Augmentations", run_step())

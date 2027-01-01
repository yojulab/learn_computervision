"""L2 실습: 원본 -> 정제(CLAHE/블러) -> 증강 -> 리포트 그리드 E2E 전처리 러너."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import albumentations as A
import cv2
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples, set_seed  # noqa: E402
from shared.viz_utils import save_comparison_grid  # noqa: E402


def clean_image(img_bgr: np.ndarray) -> np.ndarray:
    """LAB L채널 CLAHE 조명 보정과 경량 가우시안 노이즈 완화를 수행합니다."""
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    l_ch, a_ch, b_ch = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
    l_enh = clahe.apply(l_ch)
    merged = cv2.merge([l_enh, a_ch, b_ch])
    enhanced_bgr = cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)
    return cv2.GaussianBlur(enhanced_bgr, (3, 3), 0.6)


def run_e2e_batch(batch_dir: Path, seed: int = 42) -> dict[str, object]:
    """batch_parts 이미지 전체에 대해 정제 및 증강 파이프라인을 실행합니다."""
    aug_pipe = A.Compose(
        [
            A.HorizontalFlip(p=0.5),
            A.RandomBrightnessContrast(brightness_limit=0.15, contrast_limit=0.15, p=0.7),
            A.Rotate(limit=10, p=0.7),
        ]
    )

    image_paths = sorted(batch_dir.glob("*.png"))
    grid_images: list[np.ndarray] = []
    grid_titles: list[str] = []
    metrics: list[dict[str, object]] = []

    for idx, img_path in enumerate(image_paths):
        raw_bgr = cv2.imread(str(img_path))
        if raw_bgr is None:
            continue
        cleaned_bgr = clean_image(raw_bgr)
        cleaned_rgb = cv2.cvtColor(cleaned_bgr, cv2.COLOR_BGR2RGB)

        cur_seed = seed + idx
        set_seed(cur_seed)
        if hasattr(aug_pipe, "set_random_seed"):
            aug_pipe.set_random_seed(cur_seed)
        aug_rgb = aug_pipe(image=cleaned_rgb)["image"]
        aug_bgr = cv2.cvtColor(aug_rgb, cv2.COLOR_RGB2BGR)

        raw_mean = float(cv2.cvtColor(raw_bgr, cv2.COLOR_BGR2GRAY).mean())
        clean_mean = float(cv2.cvtColor(cleaned_bgr, cv2.COLOR_BGR2GRAY).mean())
        metrics.append(
            {
                "file": img_path.name,
                "seed": cur_seed,
                "raw_luma_mean": round(raw_mean, 2),
                "clean_luma_mean": round(clean_mean, 2),
                "luma_delta": round(clean_mean - raw_mean, 2),
            }
        )
        grid_images.extend([raw_bgr, cleaned_bgr, aug_bgr])
        grid_titles.extend([f"{img_path.stem}: Raw", "Cleaned (CLAHE)", f"Augmented (s={cur_seed})"])

    out_dir = OUTPUT_DIR / "ch06" / "l2_e2e_runner"
    out_dir.mkdir(parents=True, exist_ok=True)
    grid_path = save_comparison_grid(
        images=grid_images,
        titles=grid_titles,
        out_path=out_dir / "e2e_preprocess_grid.png",
        suptitle="Ch06 L2: E2E Preprocess Runner (Raw -> Clean -> Augment)",
        cols=3,
    )
    report = {
        "processed_count": len(metrics),
        "grid_path": str(grid_path),
        "items": metrics,
    }
    report_path = out_dir / "e2e_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    samples_dir = ensure_samples()
    report = run_e2e_batch(samples_dir / "batch_parts")
    print(f"[e2e_runner] 처리 완료: {report['processed_count']}장 -> {report['grid_path']}")


if __name__ == "__main__":
    main()

"""L2 실습: 원본 -> 정제(CLAHE/블러) -> 증강 -> 리포트 그리드 E2E 전처리 러너."""

from __future__ import annotations

import json
import sys
from pathlib import Path

# AlbumentationsX 패키지는 `import albumentations as A` 네임스페이스를 유지합니다.
import albumentations as A
import cv2
import numpy as np

# 저장소 루트를 sys.path에 추가해 공통 모듈(shared.*)을 임포트합니다.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples, set_seed  # noqa: E402
from shared.viz_utils import save_comparison_grid  # noqa: E402


def clean_image(img_bgr: np.ndarray) -> np.ndarray:
    """LAB L채널 CLAHE 조명 보정과 경량 가우시안 노이즈 완화를 수행합니다."""
    # 입력/출력: (H, W, 3) uint8 BGR. 색상 왜곡을 피하려 LAB 색공간에서 명도(L)만 보정합니다.
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    l_ch, a_ch, b_ch = cv2.split(lab)
    # clipLimit=2.2는 과도한 노이즈 증폭을 막고, tileGridSize=(8, 8)로 국소 영역별 대비를 높입니다.
    clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
    l_enh = clahe.apply(l_ch)
    merged = cv2.merge([l_enh, a_ch, b_ch])
    enhanced_bgr = cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)
    # 3x3 커널, sigma=0.6의 약한 가우시안 블러로 센서 잔노이즈만 부드럽게 완화합니다.
    return cv2.GaussianBlur(enhanced_bgr, (3, 3), 0.6)


def run_e2e_batch(batch_dir: Path, seed: int = 42) -> dict[str, object]:
    """batch_parts 이미지 전체에 대해 정제 및 증강 파이프라인을 실행합니다."""
    # AlbumentationsX 2.7.7 API: brightness_range / contrast_range / angle_range 사용
    aug_pipe = A.Compose(
        [
            A.HorizontalFlip(p=0.5),
            A.RandomBrightnessContrast(
                brightness_range=(-0.15, 0.15),
                contrast_range=(-0.15, 0.15),
                p=0.7,
            ),
            A.Rotate(angle_range=(-10, 10), p=0.7),
        ]
    )

    image_paths = sorted(batch_dir.glob("*.png"))
    grid_images: list[np.ndarray] = []
    grid_titles: list[str] = []
    metrics: list[dict[str, object]] = []

    for idx, img_path in enumerate(image_paths):
        # OpenCV로 (H, W, 3) uint8 BGR 이미지를 읽습니다.
        raw_bgr = cv2.imread(str(img_path))
        if raw_bgr is None:
            continue
        cleaned_bgr = clean_image(raw_bgr)
        # AlbumentationsX 입력 규격(RGB)으로 채널 순서를 변환합니다.
        cleaned_rgb = cv2.cvtColor(cleaned_bgr, cv2.COLOR_BGR2RGB)

        # 이미지별로 서로 다르지만 재현 가능한 시드를 부여합니다.
        cur_seed = seed + idx
        set_seed(cur_seed)
        if hasattr(aug_pipe, "set_random_seed"):
            aug_pipe.set_random_seed(cur_seed)
        aug_rgb = aug_pipe(image=cleaned_rgb)["image"]
        # 시각화 그리드(assume_bgr=True)와 일관성을 맞추기 위해 BGR로 되돌립니다.
        aug_bgr = cv2.cvtColor(aug_rgb, cv2.COLOR_RGB2BGR)

        # 그레이스케일 평균 휘도를 비교해 CLAHE 정제 전후 밝기 변화량(luma_delta)을 기록합니다.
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
        grid_titles.extend(
            [f"{img_path.stem}: Raw", "Cleaned (CLAHE)", f"Augmented (s={cur_seed})"]
        )

    # 3열(Raw | Cleaned | Augmented) 비교 그리드 PNG와 정량 리포트 JSON을 저장합니다.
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

# %% [markdown]
# # 02. Albumentations 2.x 기본 데이터 증강 파이프라인
# `A.HorizontalFlip`, `A.RandomBrightnessContrast`, `A.Affine`, `A.Rotate`, `A.GaussianBlur`를
# 조합해 5개의 증강 샘플을 생성하고 그리드 이미지로 저장합니다.

# %%
from __future__ import annotations

import sys
from pathlib import Path

import albumentations as A
import cv2
import numpy as np

_start = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd().resolve()
REPO_ROOT = next((p for p in (_start, *_start.parents) if (p / "shared").is_dir()), _start)
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples, set_seed  # noqa: E402
from shared.viz_utils import save_comparison_grid  # noqa: E402

# %%
samples_dir = ensure_samples()
img_bgr = cv2.imread(str(samples_dir / "batch_parts" / "part_01.png"))
if img_bgr is None:
    raise FileNotFoundError("part_01.png 로드 실패")
img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

# Albumentations 2.x 호환 API만 사용
transform = A.Compose(
    [
        A.HorizontalFlip(p=0.5),
        A.RandomBrightnessContrast(brightness_limit=0.2, contrast_limit=0.2, p=0.8),
        A.Affine(scale=(0.9, 1.1), translate_percent=(-0.05, 0.05), rotate=(-12, 12), p=0.8),
        A.GaussianBlur(blur_limit=(3, 5), p=0.4),
    ]
)

# %%
images: list[np.ndarray] = [img_rgb]
titles: list[str] = ["Original (RGB)"]

for idx in range(5):
    seed = 100 + idx
    set_seed(seed)
    if hasattr(transform, "set_random_seed"):
        transform.set_random_seed(seed)
    augmented = transform(image=img_rgb)["image"]
    images.append(augmented)
    titles.append(f"Aug #{idx + 1} (seed={seed})")

# %%
out_dir = OUTPUT_DIR / "ch06" / "l1_02_albumentations"
out_dir.mkdir(parents=True, exist_ok=True)
grid_path = save_comparison_grid(
    images=images,
    titles=titles,
    out_path=out_dir / "albumentations_basic_grid.png",
    suptitle="Ch06 L1-02: Albumentations Basic Pipeline",
    cols=3,
    assume_bgr=False,
)
print(f"[albumentations] 5개 증강 샘플 저장 완료: {grid_path}")

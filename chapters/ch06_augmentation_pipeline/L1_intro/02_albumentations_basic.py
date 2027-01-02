# %% [markdown]
# # 02. AlbumentationsX 기본 데이터 증강 파이프라인
# `A.HorizontalFlip`, `A.RandomBrightnessContrast`, `A.Affine`, `A.GaussianBlur`를
# 조합해 5개의 증강 샘플을 생성하고 그리드 이미지로 저장합니다.
# (패키지: `pip install albumentationsx`, 임포트 네임스페이스는 `albumentations` 유지)

# %%
from __future__ import annotations

import sys
from pathlib import Path

# AlbumentationsX는 기존과 동일하게 `import albumentations as A`로 임포트합니다.
import albumentations as A
import cv2
import numpy as np

# 현재 파일(또는 노트북 실행 위치)에서 위로 탐색해 `shared/` 폴더가 있는 저장소 루트를 찾습니다.
_start = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd().resolve()
REPO_ROOT = next((p for p in (_start, *_start.parents) if (p / "shared").is_dir()), _start)
# 저장소 루트를 모듈 검색 경로에 추가해 공통 유틸(`shared.*`)을 안정적으로 임포트합니다.
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples, set_seed  # noqa: E402
from shared.viz_utils import save_comparison_grid  # noqa: E402

# %%
# 샘플 데이터 폴더가 없으면 합성 이미지를 자동 생성하고 경로를 반환합니다.
samples_dir = ensure_samples()
# OpenCV는 이미지를 (H, W, 3) shape, uint8 dtype, BGR 채널 순서로 읽습니다.
img_bgr = cv2.imread(str(samples_dir / "batch_parts" / "part_01.png"))
if img_bgr is None:
    raise FileNotFoundError("part_01.png 로드 실패")
# AlbumentationsX는 표준 RGB 채널 순서를 기대하므로 BGR -> RGB로 변환합니다.
img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

# AlbumentationsX 2.7.7 호환 API 사용:
# - brightness_range / contrast_range: 밝기·대비 변화 폭 (구 limit 대체)
# - blur_range: 가우시안 블러 커널 크기 범위 (구 blur_limit 대체)
# - p: 각 변환을 적용할 확률(0.0 ~ 1.0)
transform = A.Compose(
    [
        A.HorizontalFlip(p=0.5),
        A.RandomBrightnessContrast(
            brightness_range=(-0.2, 0.2),
            contrast_range=(-0.2, 0.2),
            p=0.8,
        ),
        A.Affine(scale=(0.9, 1.1), translate_percent=(-0.05, 0.05), rotate=(-12, 12), p=0.8),
        A.GaussianBlur(blur_range=(3, 5), p=0.4),
    ]
)

# %%
# 비교 그리드 첫 칸에 원본 RGB 이미지를 넣고, 이후 5개의 증강 결과를 순서대로 담습니다.
images: list[np.ndarray] = [img_rgb]
titles: list[str] = ["Original (RGB)"]

for idx in range(5):
    # 매 반복마다 시드를 명시적으로 고정해 동일한 증강 결과를 재현할 수 있게 합니다.
    seed = 100 + idx
    set_seed(seed)
    # 파이프라인 내부 난수 생성기(RNG)도 같은 시드로 초기화합니다.
    if hasattr(transform, "set_random_seed"):
        transform.set_random_seed(seed)
    # 입력/출력 모두 (H, W, 3) uint8 RGB 배열입니다.
    augmented = transform(image=img_rgb)["image"]
    images.append(augmented)
    titles.append(f"Aug #{idx + 1} (seed={seed})")

# %%
# 결과 이미지를 저장할 폴더를 생성합니다(이미 있어도 오류 없음).
out_dir = OUTPUT_DIR / "ch06" / "l1_02_albumentations"
out_dir.mkdir(parents=True, exist_ok=True)
# 이미지가 이미 RGB이므로 assume_bgr=False로 지정해 색상 왜곡 없이 3열 그리드로 저장합니다.
grid_path = save_comparison_grid(
    images=images,
    titles=titles,
    out_path=out_dir / "albumentations_basic_grid.png",
    suptitle="Ch06 L1-02: AlbumentationsX Basic Pipeline",
    cols=3,
    assume_bgr=False,
)
print(f"[albumentations] 5개 증강 샘플 저장 완료: {grid_path}")

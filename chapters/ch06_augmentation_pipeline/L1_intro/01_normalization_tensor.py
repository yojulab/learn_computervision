# %% [markdown]
# # 01. 정규화(Normalization)와 딥러닝 텐서(CHW) 변환
# OpenCV BGR `(H, W, C) uint8` 이미지를 RGB 변환 → `[0, 1]` 스케일링 →
# ImageNet mean/std 표준화 → PyTorch/ONNX 표준 `(1, C, H, W) float32` 배치 텐서로 변환합니다.

# %%
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np

# 저장소 루트를 찾아 sys.path에 추가해 공통 모듈(shared.*)을 임포트합니다.
_start = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd().resolve()
REPO_ROOT = next((p for p in (_start, *_start.parents) if (p / "shared").is_dir()), _start)
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples  # noqa: E402
from shared.viz_utils import save_comparison_grid  # noqa: E402

# 사전학습 모델(ResNet, ViT 등)과 동일한 분포를 맞추기 위한 ImageNet RGB 통계 상수입니다.
IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

# %%
samples_dir = ensure_samples()
img_bgr = cv2.imread(str(samples_dir / "part_lowlight.png"))
if img_bgr is None:
    raise FileNotFoundError("part_lowlight.png 로드 실패")

img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
resized = cv2.resize(img_rgb, (224, 224), interpolation=cv2.INTER_LINEAR)

# [0, 1] 스케일링 및 ImageNet 표준화 (float32 연산으로 소수 정밀도 확보)
scaled_01 = resized.astype(np.float32) / 255.0
standardized = (scaled_01 - IMAGENET_MEAN) / IMAGENET_STD

# HWC (224, 224, 3) -> CHW (3, 224, 224) -> NCHW 배치 텐서 (1, 3, 224, 224)
tensor_chw = np.transpose(standardized, (2, 0, 1))
tensor_nchw = np.expand_dims(tensor_chw, axis=0)

# 역정규화(시각화 검증용): 원본 RGB와 최대 픽셀 오차(max_err)가 1 이하인지 확인합니다.
recovered = np.clip((standardized * IMAGENET_STD + IMAGENET_MEAN) * 255.0, 0, 255).astype(np.uint8)
max_err = float(np.max(np.abs(resized.astype(np.int16) - recovered.astype(np.int16))))

# %%
print(f"[raw]   shape={img_bgr.shape}, dtype={img_bgr.dtype}")
print(f"[0-1]   min={scaled_01.min():.3f}, max={scaled_01.max():.3f}, mean={scaled_01.mean():.3f}")
print(
    f"[norm]  min={standardized.min():.3f}, max={standardized.max():.3f}, "
    f"std={standardized.std():.3f}"
)
print(f"[NCHW]  shape={tensor_nchw.shape}, dtype={tensor_nchw.dtype}")
print(f"[roundtrip] max pixel diff = {max_err:.1f}")

# %%
out_dir = OUTPUT_DIR / "ch06" / "l1_01_tensor_norm"
out_dir.mkdir(parents=True, exist_ok=True)
norm_vis = np.clip(
    (standardized - standardized.min()) / max(float(np.ptp(standardized)), 1e-6) * 255.0, 0, 255
)
grid_path = save_comparison_grid(
    images=[resized, norm_vis.astype(np.uint8), recovered],
    titles=["Resized RGB (224x224)", "Standardized (rescaled)", "Recovered RGB"],
    out_path=out_dir / "normalization_grid.png",
    suptitle="Ch06 L1-01: Normalization & NCHW Tensor Conversion",
    cols=3,
    assume_bgr=False,
)
print(f"[done] 저장 완료: {grid_path}")

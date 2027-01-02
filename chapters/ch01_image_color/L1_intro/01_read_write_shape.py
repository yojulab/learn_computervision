# %% [markdown]
# # 01. 이미지 입출력과 기본 속성 (`shape`, `dtype`, 픽셀 접근)
#
# 이 실습에서는 OpenCV와 NumPy를 사용해 합성 부품 이미지(`part_lowlight.png`)를 읽고,
# 해상도·채널 수·자료형(`uint8`)을 확인한 뒤 PNG/JPEG 포맷으로 저장하며 파일 크기와
# 압축 손실(PSNR)을 비교합니다.

# %%
from __future__ import annotations

import sys
from pathlib import Path

# 현재 위치에서 위로 올라가며 shared/ 폴더가 있는 저장소 루트를 찾아 sys.path에 추가합니다.
_start = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd().resolve()
REPO_ROOT = next((p for p in (_start, *_start.parents) if (p / "shared").is_dir()), _start)
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cv2
import numpy as np

from shared.config import OUTPUT_DIR, SAMPLES_DIR, ensure_samples
from shared.viz_utils import save_comparison_grid, save_image


# 샘플 데이터 존재를 보장하고, 결과 비교 이미지를 저장할 출력 폴더를 만듭니다.
ensure_samples()
out_dir = OUTPUT_DIR / "ch01_image_color" / "01_read_write_shape"
out_dir.mkdir(parents=True, exist_ok=True)

# IMREAD_COLOR -> (H, W, 3) uint8 BGR 배열, IMREAD_GRAYSCALE -> (H, W) uint8 1채널 배열
src_path = SAMPLES_DIR / "part_lowlight.png"
img_bgr = cv2.imread(str(src_path), cv2.IMREAD_COLOR)
if img_bgr is None:
    raise FileNotFoundError(f"이미지를 읽을 수 없습니다: {src_path}")

img_gray = cv2.imread(str(src_path), cv2.IMREAD_GRAYSCALE)
if img_gray is None:
    raise FileNotFoundError(f"그레이스케일 이미지를 읽을 수 없습니다: {src_path}")

# %%
# 기본 속성 확인: NumPy 배열은 (H, W, C) 순서
h, w, c = img_bgr.shape
print(
    f"[BGR]  shape={img_bgr.shape}, dtype={img_bgr.dtype}, "
    f"min={img_bgr.min()}, max={img_bgr.max()}"
)
print(
    f"[GRAY] shape={img_gray.shape}, dtype={img_gray.dtype}, "
    f"min={img_gray.min()}, max={img_gray.max()}"
)
print(f"해상도: {w} x {h}, 채널 수: {c}, 총 픽셀 수: {h * w:,}")

# 단일 픽셀 값 확인 (y, x) 순서 주의
sample_y, sample_x = 175, 180  # Red cap 영역
b_val, g_val, r_val = img_bgr[sample_y, sample_x]
print(f"Red cap 픽셀 (x={sample_x}, y={sample_y}) BGR=({b_val}, {g_val}, {r_val})")

# %%
# 무손실 PNG와 손실 JPEG(품질 50) 저장 및 파일 크기·PSNR 비교
png_path = save_image(img_bgr, out_dir / "copy_lossless.png")
jpg_path = out_dir / "copy_q50.jpg"
cv2.imwrite(str(jpg_path), img_bgr, [cv2.IMWRITE_JPEG_QUALITY, 50])
img_jpg = cv2.imread(str(jpg_path), cv2.IMREAD_COLOR)

# MSE(평균제곱오차)를 계산하기 위해 uint8을 float32로 변환해야 언더플로를 피합니다.
mse = float(np.mean((img_bgr.astype(np.float32) - img_jpg.astype(np.float32)) ** 2))
# PSNR(dB): 원본과 압축 결과의 품질 지표로, 값이 높을수록 손실이 적습니다.
psnr = float("inf") if mse == 0.0 else float(10.0 * np.log10((255.0**2) / mse))
print(f"PNG 크기: {png_path.stat().st_size:,} bytes")
print(f"JPG(Q=50) 크기: {jpg_path.stat().st_size:,} bytes | PSNR={psnr:.2f} dB")

# 중앙 영역 확대 시각화 (픽셀 격자 차이 확인)
y1, y2, x1, x2 = 135, 225, 140, 230
diff_map = cv2.absdiff(img_bgr, img_jpg)
diff_boost = np.clip(diff_map.astype(np.uint16) * 10, 0, 255).astype(np.uint8)

grid_path = save_comparison_grid(
    images=[
        img_bgr,
        img_gray,
        img_jpg[y1:y2, x1:x2],
        diff_boost[y1:y2, x1:x2],
    ],
    titles=[
        f"BGR ({w}x{h}x{c})",
        f"Grayscale ({img_gray.shape[1]}x{img_gray.shape[0]})",
        "JPEG Q=50 Zoom",
        "AbsDiff x10 Zoom",
    ],
    out_path=out_dir / "comparison_io.png",
    suptitle="Ch01-01: Image I/O, Shape & JPEG Compression",
    cols=4,
)
print(f"[완료] 비교 이미지 저장: {grid_path}")

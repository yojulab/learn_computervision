# Chapter 06 - L1 기초 (`L1_intro`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch06_augmentation_pipeline.md](../../../docs/ch06_augmentation_pipeline.md)

OpenCV BGR 배열을 모델 입력 텐서 `(N, C, H, W) float32`로 변환하는 과정과 Albumentations 2.x 호환 기본 증강을 익힙니다.

## 변환 흐름

```mermaid
flowchart LR
    R["BGR uint8 (H, W, C)"] --> S["RGB + Resize + [0, 1]"]
    S --> N["ImageNet 표준화"]
    N --> T["float32 텐서 (1, C, H, W)"]
```

## 스크립트 목록

| 파일 | 핵심 개념 | 주요 출력 |
| :--- | :--- | :--- |
| [01_normalization_tensor.py](./01_normalization_tensor.py) | RGB 변환, `[0,1]` 스케일링, ImageNet mean/std, NCHW 변환 | `output/ch06/l1_01_tensor_norm/normalization_grid.png` |
| [02_albumentations_basic.py](./02_albumentations_basic.py) | `HorizontalFlip`, `RandomBrightnessContrast`, `Affine`, `GaussianBlur` | `output/ch06/l1_02_albumentations/albumentations_basic_grid.png` |

## 실행 방법

```bash
python3 chapters/ch06_augmentation_pipeline/L1_intro/01_normalization_tensor.py
python3 chapters/ch06_augmentation_pipeline/L1_intro/02_albumentations_basic.py
```

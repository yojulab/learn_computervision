# Chapter 06 - L1 기초 (`L1_intro`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch06_augmentation_pipeline.md](../../../docs/ch06_augmentation_pipeline.md)

OpenCV BGR 배열을 모델 입력 텐서 `(N, C, H, W) float32`로 변환하는 과정과 AlbumentationsX 호환 기본 증강을 익힙니다.

> **이 단계가 필요한 이유**: `Ch.05`에서 검증된 데이터셋이라도 채널/스케일 불일치나 데이터 다양성 부족 상태로는 딥러닝 학습 성능이 나오지 않습니다. (한계: BBox 좌표 동기화와 배치 E2E 실행은 `L2_practice`, 재현성 감사는 `L3_advanced`에서 완성합니다.)

## 변환 흐름

```mermaid
flowchart LR
    R["BGR uint8 (H, W, C)"] --> S["RGB + Resize + [0, 1]"]
    S --> N["ImageNet 표준화"]
    N --> T["float32 텐서 (1, C, H, W)"]
```

## 스크립트 목록

| 파일 | 핵심 개념 | 사용 이유 · 한계/보완 |
| :--- | :--- | :--- |
| [01_normalization_tensor.py](./01_normalization_tensor.py) | RGB 변환, `[0,1]` 스케일링, ImageNet mean/std, NCHW 변환 | 사전학습 모델(ResNet/ViT) 수렴 보장 (특수 도메인 대규모 데이터는 자체 통계 권장) |
| [02_albumentations_basic.py](./02_albumentations_basic.py) | `HorizontalFlip`, `RandomBrightnessContrast`, `Affine`, `GaussianBlur` | 조명·초점 편차 대응 소량 데이터 확장 (도메인 의미가 깨지는 변환은 배제 필요) |

## 실행 방법

```bash
python3 chapters/ch06_augmentation_pipeline/L1_intro/01_normalization_tensor.py
python3 chapters/ch06_augmentation_pipeline/L1_intro/02_albumentations_basic.py
```

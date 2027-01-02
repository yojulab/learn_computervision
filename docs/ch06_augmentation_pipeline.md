# Chapter 06 교안: 정규화·데이터 증강(AlbumentationsX) 파이프라인

## 기술 사용 이유 · 실무 업무 예시 · 한계와 보완

| 항목 | 핵심 내용 |
| :--- | :--- |
| **사용 이유 & 분야·업무 예시** | **소량 제조 결함 데이터셋 확장**, **AlbumentationsX BBox 동기화 증강**, ImageNet 정규화 텐서 변환 및 MLOps 재현성 증명을 위해 사용합니다. |
| **이전 미해결 한계 → 해결점** | 이미지만 수동 회전·반전하면 정답 박스가 허공에 남고, 시드 미고정 시 팀별 결과 불일치 → `min_visibility` BBox 동기화, NCHW 표준화, SHA-256 시드 감사로 해결합니다. |
| **부족한 점(한계) & 다음 연결** | 도메인 의미가 깨지는 변환(계기판 좌우 반전 등)은 배제해야 하며, 모델 학습·평가·경량화 서빙은 후속 저장소(`learn_dl_cnn_core` → `learn_detection_tracking` → `learn_optimization_mlops`)로 이어집니다. |

## 1. 학습 목표

- OpenCV `(H, W, C) uint8` 이미지를 모델 입력 표준인 `(N, C, H, W) float32` 텐서로 변환하고 역정규화로 손실을 검증한다.
- AlbumentationsX (`pip install albumentationsx`, 임포트는 기존과 동일하게 `import albumentations as A`) 호환 API로 이미지 증강 파이프라인을 구성하고 바운딩박스 동기화(`min_visibility`)를 적용한다.
- `Raw -> Clean -> Augment` E2E 배치 러너와 시드 재현성·경계 유효성 감사 JSON을 통해 MLOps 신뢰성을 확보한다.

## 2. E2E 전처리 및 감사 흐름

```mermaid
flowchart LR
    R["원본 이미지 (BGR)"] --> C["CLAHE 정제"]
    C --> A["AlbumentationsX 증강"]
    A --> B["BBox 동기화 및 필터"]
    B --> N["RGB 정규화 및 NCHW 텐서"]
    B --> U["SHA-256 시드 재현성 감사"]
```

## 3. AlbumentationsX 주요 API 매핑

| 변환 역할 | 사용 API | 비고 |
| :--- | :--- | :--- |
| 좌우 반전 | `A.HorizontalFlip(p=0.5)` | 이미지와 BBox 자동 동기화 |
| 밝기·대비 | `A.RandomBrightnessContrast(brightness_range=(-0.2, 0.2), contrast_range=(-0.2, 0.2), p=...)` | 조명 편차 대응 |
| 아핀 변환 | `A.Affine(scale=..., translate_percent=..., rotate=...)` | 구 `ShiftScaleRotate` 대체 |
| 회전 | `A.Rotate(angle_range=(-10, 10), p=0.7)` | 경량 회전 증강 |
| 블러 | `A.GaussianBlur(blur_range=(3, 5))` | 초점 흔들림 모사 |
| 박스 파라미터 | `A.BboxParams(coord_format="coco", min_visibility=0.3)` | 잘린 박스 자동 제거 |

## 4. 재현성 감사 기준 (`deterministic_aug_audit.py`)

- 동일 시드(`42`, `77`, `123`)로 2회 실행한 결과 이미지의 SHA-256 해시와 바운딩박스 좌표가 100% 일치해야 합니다.
- AlbumentationsX 내부 난수 상태까지 고정하기 위해 `set_seed(seed)`와 `pipeline.set_random_seed(seed)`(또는 `A.Compose(..., seed=seed)`)를 함께 호출합니다.
- 모든 생존 바운딩박스는 이미지 경계 `[0, width] x [0, height]` 안에 있어야 하며 `width > 0, height > 0`을 만족해야 합니다.

## 5. 실습 파일 안내

- 챕터 허브: [ch06_augmentation_pipeline/README.md](../chapters/ch06_augmentation_pipeline/README.md)
- L1 기초: [01_normalization_tensor.py](../chapters/ch06_augmentation_pipeline/L1_intro/01_normalization_tensor.py), [02_albumentations_basic.py](../chapters/ch06_augmentation_pipeline/L1_intro/02_albumentations_basic.py)
- L2 실습: [bbox_sync_augmentor.py](../chapters/ch06_augmentation_pipeline/L2_practice/bbox_sync_augmentor.py), [e2e_preprocess_runner.py](../chapters/ch06_augmentation_pipeline/L2_practice/e2e_preprocess_runner.py)
- L3 심화: [deterministic_aug_audit.py](../chapters/ch06_augmentation_pipeline/L3_advanced/deterministic_aug_audit.py)

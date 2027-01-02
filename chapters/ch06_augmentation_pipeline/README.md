# Chapter 06. 정규화·데이터 증강(AlbumentationsX) 파이프라인

> 상위 허브: [chapters/README.md](../README.md) | 상세 교안: [docs/ch06_augmentation_pipeline.md](../../docs/ch06_augmentation_pipeline.md)

딥러닝 입력 텐서 변환(NCHW 정규화)부터 AlbumentationsX(`pip install albumentationsx`, `import albumentations as A`) 기반 바운딩박스 동기화 증강, 배치 E2E 전처리 러너, 시드 재현성·유효성 감사까지 다룹니다.

## 학습 흐름

```mermaid
flowchart LR
    A["L1_intro (정규화 및 기본 증강)"] --> B["L2_practice (BBox 동기화 및 E2E)"]
    B --> C["L3_advanced (재현성 감사)"]
    C --> D["output/ch06 (그리드 및 감사 JSON)"]
```

## 단계별 구성

| 레벨 | 디렉터리 | 주요 내용 | 산출물 경로 |
| :--- | :--- | :--- | :--- |
| **L1 기초** | [L1_intro](./L1_intro/README.md) | ImageNet 정규화 텐서 변환 및 AlbumentationsX 기본 증강 | `output/ch06/l1_*` |
| **L2 실습** | [L2_practice](./L2_practice/README.md) | `min_visibility` BBox 동기화 증강 및 E2E 배치 러너 | `output/ch06/l2_*` |
| **L3 심화** | [L3_advanced](./L3_advanced/README.md) | 시드 해시 재현성 및 바운딩박스 경계 유효성 감사 | `output/ch06/l3_*` |

## 상세 교안

- [ch06_augmentation_pipeline.md](../../docs/ch06_augmentation_pipeline.md)

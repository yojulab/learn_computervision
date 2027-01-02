# Chapter 06. 정규화·데이터 증강(AlbumentationsX) 파이프라인

> 상위 허브: [chapters/README.md](../README.md) | 상세 교안: [docs/ch06_augmentation_pipeline.md](../../docs/ch06_augmentation_pipeline.md)

딥러닝 입력 텐서 변환(NCHW 정규화)부터 AlbumentationsX(`pip install albumentationsx`, `import albumentations as A`) 기반 바운딩박스 동기화 증강, 배치 E2E 전처리 러너, 시드 재현성·유효성 감사까지 다룹니다.

### 왜 배우는가 · 현업 적용 예시 · 이전 한계와 해결

| 기법/기능 | 사용 이유 & 업무 예시 | 이전 방식의 한계 → 해결점 | 부족한 점(주의/보완) |
| :--- | :--- | :--- | :--- |
| **ImageNet 정규화 · NCHW 텐서** | OpenCV `(H,W,C) uint8`을 PyTorch 사전학습 모델 입력 규격으로 무손실 변환 | 스케일/채널 불일치 시 전이학습 수렴 실패 → RGB + `[0,1]` + mean/std 표준화 및 역검증 | 자체 도메인 대규모 학습 시에는 ImageNet 대신 데이터셋 자체 통계 산출 권장 |
| **AlbumentationsX 기본 증강** | 소량 제조 결함 데이터셋에서 조명·초점·기울기 편차 내성 확보 | 원본만 반복 학습하면 과적합 심화 → 최신 API(`brightness_range`, `blur_range`, `Affine`)로 확장 | 숫자 계기판의 좌우 반전처럼 도메인 의미가 깨지는 변환은 배제해야 함 |
| **BBox 동기화 (`min_visibility`)** | 객체 탐지 학습 중 이미지와 정답 박스 좌표가 어긋나는 사고 원천 방지 | OpenCV로 이미지만 회전/반전하면 박스가 허공에 남음 → BBox 동시 변환 및 잘린 라벨 자동 제거 | 아주 작은 결함 박스는 과도한 회전·크롭 시 잘려 소실될 수 있음 |
| **E2E 러너 & SHA-256 감사** | 전처리 파이프라인 일괄 실행 및 팀·CI 간 증강 결과 재현성 증명 | 난수 시드 미고정 시 버그 재현 불가 → `seed` 고정 + 2회 실행 해시·경계 유효성 자동 감사 | 실제 학습 시에는 에폭별 다양성을 위해 결정론적 시드 정책을 검증/학습으로 분리 |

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

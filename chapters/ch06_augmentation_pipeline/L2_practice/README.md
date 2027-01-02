# Chapter 06 - L2 실습 (`L2_practice`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch06_augmentation_pipeline.md](../../../docs/ch06_augmentation_pipeline.md)

객체 검출 학습용 바운딩박스 동기화 증강과 `Raw -> Clean -> Augment` 일괄 전처리 러너를 구현합니다.

> **L1 대비 이 단계가 필요한 이유**: `L1`의 단순 이미지 증강을 객체 탐지 데이터셋에 그대로 적용하면 정답 박스가 허공에 남는 치명적 사고가 발생합니다. BBox 동기화와 배치 정제 러너로 실무 안정성을 높입니다. (한계: 동일 시드 재현성 자동 증명은 `L3_advanced`에서 수행합니다.)

## E2E 실행 구조

```mermaid
flowchart LR
    A["batch_parts/*.png"] --> B["CLAHE + 경량 블러 정제"]
    B --> C["AlbumentationsX 증강"]
    C --> D["비교 그리드 및 JSON 리포트"]
```

## 스크립트 목록

| 파일 | 핵심 기능 | 사용 이유 · 한계/보완 |
| :--- | :--- | :--- |
| [bbox_sync_augmentor.py](./bbox_sync_augmentor.py) | COCO BBox 동기화 및 `min_visibility=0.3` 필터링 | 기하 증강 시 라벨 이탈 방지 및 잘린 박스 제거 (초소형 결함은 과도한 크롭 시 소실 주의) |
| [e2e_preprocess_runner.py](./e2e_preprocess_runner.py) | 배치 이미지 정제·증강·휘도 변화 리포트 생성 | `Raw→Clean→Augment` 원클릭 검증 (모델 학습 루프 내 온더플라이 증강은 후속 과정 연결) |

## 실행 방법

```bash
python3 chapters/ch06_augmentation_pipeline/L2_practice/bbox_sync_augmentor.py
python3 chapters/ch06_augmentation_pipeline/L2_practice/e2e_preprocess_runner.py
```

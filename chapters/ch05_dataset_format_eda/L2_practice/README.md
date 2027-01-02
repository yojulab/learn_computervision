# Chapter 05 - L2 실습 (`L2_practice`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch05_dataset_format_eda.md](../../../docs/ch05_dataset_format_eda.md)

학습 파이프라인 투입 전에 필수적인 포맷 변환(COCO → YOLO)과 이상 어노테이션 탐지(EDA)를 자동화합니다.

> **L1 대비 이 단계가 필요한 이유**: 개별 샘플 파싱만으로는 수천 장 데이터셋의 경계 이탈·누락·불균형을 놓치기 쉽습니다. 변환과 품질 게이트를 CLI로 자동화해 학습 실패를 사전 차단합니다. (한계: 데이터 수량 부족 해결과 증강·텐서화는 `Ch.06`으로 이어집니다.)

## 검증 워크플로우

```mermaid
flowchart LR
    J["coco_instances.json"] --> E["dataset_eda_validator"]
    J --> Y["coco_to_yolo_converter"]
    E --> R["eda_report.json"]
    Y --> O["labels/*.txt 및 data.yaml"]
```

## 스크립트 목록

| 파일 | 핵심 기능 | 사용 이유 · 한계/보완 |
| :--- | :--- | :--- |
| [coco_to_yolo_converter.py](./coco_to_yolo_converter.py) | 경계 클리핑 포함 COCO → YOLO 변환 및 `data.yaml` 생성 | 수동 변환 오류 및 범위 이탈 예외 방지 (오분류 라벨 자체는 수정 불가) |
| [dataset_eda_validator.py](./dataset_eda_validator.py) | 클래스 불균형·라벨 누락·초소형·범위 이탈 진단 | 학습 전 불량 데이터 조기 차단 (탐지 후 실제 배경/삭제 여부는 사람 검수 필요) |

## 실행 방법

```bash
python3 chapters/ch05_dataset_format_eda/L2_practice/coco_to_yolo_converter.py
python3 chapters/ch05_dataset_format_eda/L2_practice/dataset_eda_validator.py
```

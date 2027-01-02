# Chapter 05 - L2 실습 (`L2_practice`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch05_dataset_format_eda.md](../../../docs/ch05_dataset_format_eda.md)

학습 파이프라인 투입 전에 필수적인 포맷 변환(COCO → YOLO)과 이상 어노테이션 탐지(EDA)를 자동화합니다.

## 검증 워크플로우

```mermaid
flowchart LR
    J["coco_instances.json"] --> E["dataset_eda_validator"]
    J --> Y["coco_to_yolo_converter"]
    E --> R["eda_report.json"]
    Y --> O["labels/*.txt 및 data.yaml"]
```

## 스크립트 목록

| 파일 | 핵심 기능 | 주요 산출물 |
| :--- | :--- | :--- |
| [coco_to_yolo_converter.py](./coco_to_yolo_converter.py) | 경계 클리핑 포함 COCO → YOLO 변환 및 `data.yaml` 생성 | `output/ch05/l2_coco_to_yolo/data.yaml` |
| [dataset_eda_validator.py](./dataset_eda_validator.py) | 클래스 불균형·라벨 누락·초소형·범위 이탈 진단 | `output/ch05/l2_dataset_eda/eda_report.json` |

## 실행 방법

```bash
python3 chapters/ch05_dataset_format_eda/L2_practice/coco_to_yolo_converter.py
python3 chapters/ch05_dataset_format_eda/L2_practice/dataset_eda_validator.py
```

# Chapter 05. 데이터셋 포맷(VOC/COCO/YOLO) 및 품질 EDA

> 상위 허브: [chapters/README.md](../README.md) | 상세 교안: [docs/ch05_dataset_format_eda.md](../../docs/ch05_dataset_format_eda.md)

객체 검출 대표 어노테이션 포맷인 Pascal VOC XML, COCO JSON, YOLO TXT의 좌표 체계를 이해하고, 상호 변환 및 데이터셋 품질 진단(불균형, 라벨 누락, 초소형·경계 이탈 박스)을 자동화합니다.

## 학습 흐름

```mermaid
flowchart LR
    A["L1_intro (포맷 파싱)"] --> B["L2_practice (변환 및 EDA)"]
    B --> C["output/ch05 (YOLO 라벨 및 리포트)"]
```

## 단계별 구성

| 레벨 | 디렉터리 | 주요 내용 | 산출물 경로 |
| :--- | :--- | :--- | :--- |
| **L1 기초** | [L1_intro](./L1_intro/README.md) | VOC XML, COCO JSON, YOLO TXT 파싱 및 시각화 | `output/ch05/l1_*` |
| **L2 실습** | [L2_practice](./L2_practice/README.md) | COCO → YOLO 변환기(`data.yaml`) 및 품질 진단 EDA | `output/ch05/l2_*` |

## 상세 교안

- [ch05_dataset_format_eda.md](../../docs/ch05_dataset_format_eda.md)

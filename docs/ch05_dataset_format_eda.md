# Chapter 05 교안: 데이터셋 포맷(VOC/COCO/YOLO) 및 품질 EDA

## 1. 학습 목표

- Pascal VOC XML, COCO JSON, YOLO TXT의 바운딩박스 좌표 표현과 클래스 인덱스 규칙을 정확히 구분한다.
- COCO JSON을 YOLO 학습용 `.txt` 라벨 및 `data.yaml`로 무손실(경계 클리핑 포함) 변환한다.
- 학습 전 데이터셋 품질 리스크(클래스 불균형, 라벨 누락, 초소형 박스, 경계 이탈 박스)를 자동 탐지한다.

## 2. 데이터 검증 아키텍처

```mermaid
flowchart LR
    V["VOC XML"] --> P["표준 파서"]
    C["COCO JSON"] --> P
    Y["YOLO TXT"] --> P
    C --> E["EDA 품질 진단기"]
    C --> T["COCO to YOLO 변환기"]
    E --> R["eda_report.json"]
    T --> D["labels/*.txt + data.yaml"]
```

## 3. 포맷별 좌표 체계 비교

| 포맷 | 확장자 | 박스 좌표 표현 | 좌표 단위 | 클래스 ID 기준 |
| :--- | :--- | :--- | :--- | :--- |
| **Pascal VOC** | `.xml` | `(xmin, ymin, xmax, ymax)` | 절대 픽셀 | 문자열 태그 |
| **COCO** | `.json` | `(x, y, width, height)` | 절대 픽셀 | 정수 ID (1-based 등) |
| **YOLO** | `.txt` | `(cx, cy, width, height)` | `[0, 1]` 정규화 | 정수 인덱스 (0-based) |

## 4. 품질 진단 항목 (`dataset_eda_validator.py`)

- **클래스 불균형(`imbalance_ratio_max_min`)**: 최다/최소 클래스 개수 비율을 산출해 오버샘플링·손실 가중치 필요성을 판단합니다.
- **라벨 누락 이미지(`missing_label_images`)**: `images`에는 등록되어 있으나 연결된 `annotations`가 0건인 배경/누락 샘플을 검출합니다.
- **초소형 박스(`tiny_boxes`)**: 면적 임계값(`25 px²`) 미만 또는 폭·높이 0 이하의 이상 박스를 보고합니다.
- **경계 이탈 박스(`out_of_bounds_boxes`)**: `x < 0`, `y < 0`, `x + w > width`, `y + h > height` 위반 박스를 찾아 변환 전 클리핑 대상으로 분류합니다.

## 5. 실습 파일 안내

- 챕터 허브: [ch05_dataset_format_eda/README.md](../chapters/ch05_dataset_format_eda/README.md)
- L1 기초: [01_voc_xml_parse.py](../chapters/ch05_dataset_format_eda/L1_intro/01_voc_xml_parse.py), [02_coco_json_explore.py](../chapters/ch05_dataset_format_eda/L1_intro/02_coco_json_explore.py), [03_yolo_txt_format.py](../chapters/ch05_dataset_format_eda/L1_intro/03_yolo_txt_format.py)
- L2 실습: [coco_to_yolo_converter.py](../chapters/ch05_dataset_format_eda/L2_practice/coco_to_yolo_converter.py), [dataset_eda_validator.py](../chapters/ch05_dataset_format_eda/L2_practice/dataset_eda_validator.py)

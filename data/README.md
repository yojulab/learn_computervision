# 샘플 데이터 허브 (`data/`)

외부 다운로드 없이 모든 실습을 즉시 실행할 수 있도록 `generate_samples.py`가 합성 데이터를 `data/samples/`에 생성합니다.

## 1. 샘플 데이터 생성 흐름

```mermaid
flowchart LR
    GEN["generate_samples.py"] --> IMG["part_lowlight / batch_parts"]
    GEN --> GAUGE["tilted_gauge / corners JSON"]
    GEN --> VID["conveyor_3s.mp4"]
    GEN --> ANN["VOC XML / COCO JSON / YOLO TXT"]
```

## 2. 산출 파일 목록

| 산출 파일 | 용도 | 생성 스크립트 |
| :--- | :--- | :--- |
| `samples/part_lowlight.png` | 색공간·필터·결함 ROI 실습 | [generate_samples.py](generate_samples.py) |
| `samples/tilted_gauge.png` | 원근 변환(Homography) 보정 실습 | [generate_samples.py](generate_samples.py) |
| `samples/conveyor_3s.mp4` | 비디오 리더 및 멀티스레드 스트림 실습 | [generate_samples.py](generate_samples.py) |
| `samples/annotations/*` | VOC/COCO/YOLO 파싱·변환·EDA 검증 | [generate_samples.py](generate_samples.py) |

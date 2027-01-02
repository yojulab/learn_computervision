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

## 3. 합성 데이터셋 사용 이유 및 실무 한계

- **사용 이유**: 외부 대용량 이미지나 사내 제조 데이터를 내려받지 않아도 누구나 1초 만에 동일한 입력으로 실습·테스트를 재현할 수 있게 합니다. 특히 `coco_instances.json`에는 초소형 박스·경계 이탈·라벨 누락 등 EDA 검증용 의도적 결함을 심어 두었습니다.
- **이전 방식의 한계 → 해결점**: 대용량 외부 다운로드 링크 만료·저작권·환경별 파일 누락 문제를 합성 생성기(`generate_samples.py`)로 해결했습니다.
- **부족한 점(실제 생산 데이터 이관 시 주의)**: 합성 이미지는 실제 공장의 렌즈 왜곡, 먼지·오일 오염, 다중 반사광, 복잡한 배경 텍스처, 미세 균열 분포를 100% 대변하지 못합니다. 실무 투입 전 반드시 실제 라인 촬영본으로 도메인 갭을 점검하고 라벨 검수·임계값 튜닝을 다시 수행해야 합니다.

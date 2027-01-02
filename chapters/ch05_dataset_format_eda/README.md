# Chapter 05. 데이터셋 포맷(VOC/COCO/YOLO) 및 품질 EDA

> 상위 허브: [chapters/README.md](../README.md) | 상세 교안: [docs/ch05_dataset_format_eda.md](../../docs/ch05_dataset_format_eda.md)

객체 검출 대표 어노테이션 포맷인 Pascal VOC XML, COCO JSON, YOLO TXT의 좌표 체계를 이해하고, 상호 변환 및 데이터셋 품질 진단(불균형, 라벨 누락, 초소형·경계 이탈 박스)을 자동화합니다.

### 왜 배우는가 · 현업 적용 예시 · 이전 한계와 해결

| 기법/기능 | 사용 이유 & 업무 예시 | 이전 방식의 한계 → 해결점 | 부족한 점(주의/보완) |
| :--- | :--- | :--- | :--- |
| **VOC / COCO / YOLO 파싱** | 외주 라벨링(VOC/COCO)과 YOLO 학습 엔진 간 서로 다른 좌표 체계 통일 | 절대 픽셀 vs 정규화, `xyxy` vs `xywh` vs `cxcywh`, 1-based vs 0-based 혼동 → 공통 파서 정립 | 폴리곤(세그멘테이션)·회전 박스(OBB)는 본 BBox 파서 범위 밖 |
| **COCO → YOLO 변환기** | 대량 학습 전 `labels/*.txt` 및 `data.yaml` 자동 생성 | 수동 변환 스크립트는 경계 밖 좌표·ID 오프셋 오류 유발 → 경계 Clip 포함 자동 변환 | 원본 라벨 자체가 틀린(오분류·누락) 경우는 변환만으로 해결 불가 |
| **EDA 4대 결함 검증기** | 탐지 모델 학습 버튼을 누르기 전 데이터 품질 리스크 사전 차단 | 오류를 모른 채 학습해 GPU 시간 낭비·미탐 증가 → 불균형·누락·초소형·이탈 박스 자동 진단 | 자동 진단 결과는 리포트이므로 실제 배경 여부·수정 방향은 사람 검수 필요 |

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

# 실습 챕터 허브 (`chapters/`)

모든 `L1_intro/`는 `# %%` 셀 기반 `.py`와 `.ipynb` 1:1 쌍으로 제공되며, `L2_practice/`와 `L3_advanced/`는 CLI/모듈형 `.py` 전용입니다. 모든 스크립트는 GUI 창 띄우기 없이 헤드리스 환경에서 `output/`에 결과를 저장합니다.

## 1. 난이도 단계 흐름

```mermaid
flowchart TD
    L1["L1_intro (개념·단일 기능)"] --> L2["L2_practice (실무 파이프라인)"]
    L2 --> L3["L3_advanced (성능·감사 확장)"]
```

### 왜 L1 → L2 → L3로 분리했는가?

- **L1_intro (단일 기능·원리 이해)**: 복합 파이프라인을 한 번에 보면 어떤 파라미터가 결과를 바꿨는지 파악하기 어렵습니다. 단일 API 동작을 노트북/스크립트 1:1 쌍으로 분리해 검증합니다. (한계: 하드코딩된 단일 샘플 중심이라 실무 배치 처리에 바로 투입하기 어렵습니다.)
- **L2_practice (실무 CLI·모듈화)**: L1에서 익힌 기법을 `argparse` 기반 재사용 CLI·파이프라인으로 통합해 다수 이미지·JSON 메타데이터를 자동 처리합니다. (한계: 대용량 실시간 스트림 I/O 병목이나 CI 수준 재현성 감사는 별도 설계가 필요합니다.)
- **L3_advanced (성능·감사 확장)**: 실시간 컨베이어 CCTV의 프레임 드롭을 줄이는 멀티스레드 큐(`Ch.04`)와 증강 재현성을 증명하는 SHA-256 감사(`Ch.06`)를 제공합니다. (운영 전환 시에는 예외 복구·모니터링·카메라 캘리브레이션 보강이 필요합니다.)

## 2. 챕터 디렉터리 안내

| 챕터 | 디렉터리 | 핵심 기술 |
| :--- | :--- | :--- |
| Ch.1 | [ch01_image_color](ch01_image_color/README.md) | HWC/CHW, BGR/RGB/GRAY, HSV/LAB, 색상 마스킹 |
| Ch.2 | [ch02_geometry_roi](ch02_geometry_roi/README.md) | Resize 보간법, Affine, Homography, Letterbox |
| Ch.3 | [ch03_histogram_filter](ch03_histogram_filter/README.md) | HE vs CLAHE, Gaussian/Median/Bilateral, Otsu/Adaptive |
| Ch.4 | [ch04_edge_contour_video](ch04_edge_contour_video/README.md) | Sobel/Canny, Morphology, Contour, VideoCapture, 멀티스레드 |
| Ch.5 | [ch05_dataset_format_eda](ch05_dataset_format_eda/README.md) | VOC XML, COCO JSON, YOLO TXT 변환 및 EDA 검증 |
| Ch.6 | [ch06_augmentation_pipeline](ch06_augmentation_pipeline/README.md) | Tensor 정규화, Albumentations, BBox 동기화 증강 |

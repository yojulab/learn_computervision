# 실습 챕터 허브 (`chapters/`)

모든 `L1_intro/`는 `# %%` 셀 기반 `.py`와 `.ipynb` 1:1 쌍으로 제공되며, `L2_practice/`와 `L3_advanced/`는 CLI/모듈형 `.py` 전용입니다. 모든 스크립트는 `cv2.imshow()` 없이 헤드리스 환경에서 `output/`에 결과를 저장합니다.

## 1. 난이도 단계 흐름

```mermaid
flowchart TD
    L1["L1_intro (개념·단일 기능)"] --> L2["L2_practice (실무 파이프라인)"]
    L2 --> L3["L3_advanced (성능·감사 확장)"]
```

## 2. 챕터 디렉터리 안내

| 챕터 | 디렉터리 | 핵심 기술 |
| :--- | :--- | :--- |
| Ch.1 | [ch01_image_color](ch01_image_color/README.md) | HWC/CHW, BGR/RGB/GRAY, HSV/LAB, 색상 마스킹 |
| Ch.2 | [ch02_geometry_roi](ch02_geometry_roi/README.md) | Resize 보간법, Affine, Homography, Letterbox |
| Ch.3 | [ch03_histogram_filter](ch03_histogram_filter/README.md) | HE vs CLAHE, Gaussian/Median/Bilateral, Otsu/Adaptive |
| Ch.4 | [ch04_edge_contour_video](ch04_edge_contour_video/README.md) | Sobel/Canny, Morphology, Contour, VideoCapture, 멀티스레드 |
| Ch.5 | [ch05_dataset_format_eda](ch05_dataset_format_eda/README.md) | VOC XML, COCO JSON, YOLO TXT 변환 및 EDA 검증 |
| Ch.6 | [ch06_augmentation_pipeline](ch06_augmentation_pipeline/README.md) | Tensor 정규화, Albumentations, BBox 동기화 증강 |

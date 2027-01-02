# 교안 & 웹 PPT 허브 (`docs/`)

각 챕터의 이론 요약 Markdown 교안과 **GitHub Pages 배포용 웹 PPT**(초급자 맞춤 · 3 Parts · 다이어그램/표/GitHub 코드 링크 중심)를 함께 제공합니다.

- **웹 PPT 홈**: [index.html](index.html) (`https://yojulab.github.io/learn_cv_preprocessing/`)
- **프롤로그 (4장)**: [prologue.html](prologue.html) | **메인 본편 (32장)**: [lecture.html](lecture.html) | **발표자 창**: [presenter.html](presenter.html)

## 1. 교안 구성 흐름

```mermaid
flowchart LR
    D1["Ch01 색공간"] --> D2["Ch02 기하변환"]
    D2 --> D3["Ch03 필터·이진화"]
    D3 --> D4["Ch04 엣지·비디오"]
    D4 --> D5["Ch05 포맷·EDA"]
    D5 --> D6["Ch06 증강"]
```

## 2. 챕터별 상세 교안 목록

| 문서 | 대상 챕터 | 주요 내용 |
| :--- | :--- | :--- |
| [ch01_image_color.md](ch01_image_color.md) | Ch.1 | 디지털 영상 구조, 색공간 변환 및 HSV 마스킹 |
| [ch02_geometry_roi.md](ch02_geometry_roi.md) | Ch.2 | 보간법, Affine, 원근 변환(Homography) 및 ROI |
| [ch03_histogram_filter.md](ch03_histogram_filter.md) | Ch.3 | 히스토그램 평활화, 노이즈 필터, Otsu/Adaptive |
| [ch04_edge_contour_video.md](ch04_edge_contour_video.md) | Ch.4 | 엣지 검출, 모폴로지, 윤곽선, 비디오 스트림 처리 |
| [ch05_dataset_format_eda.md](ch05_dataset_format_eda.md) | Ch.5 | VOC/COCO/YOLO 어노테이션 규격과 EDA 진단 |
| [ch06_augmentation_pipeline.md](ch06_augmentation_pipeline.md) | Ch.6 | 정규화, AlbumentationsX, 바운딩박스 동기화 증강 |

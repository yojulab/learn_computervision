# Book 2. 이미지 전처리 & 컴퓨터 비전 기초 (`learn_cv_preprocessing`)

스마트 제조 부품 외관 검사, 기울어진 설비 계기판/문서 보정, 저조도 공정 CCTV 프레임 정제를 주제로 **OpenCV · NumPy · Albumentations** 기반 영상 전처리 실습 코드와 교안을 제공합니다.

```mermaid
flowchart LR
    A["Ch01 영상·색공간"] --> B["Ch02 기하변환·ROI"]
    B --> C["Ch03 히스토그램·필터"]
    C --> D["Ch04 엣지·컨투어·비디오"]
    D --> E["Ch05 데이터셋 포맷·EDA"]
    E --> F["Ch06 증강 파이프라인"]
```

## 챕터 구성

| 챕터 | 주제 | `L1_intro` (`.py`+`.ipynb`) | `L2_practice` | `L3_advanced` | 교안 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| [ch01_image_color](chapters/ch01_image_color/README.md) | 영상 구조와 색공간 변환 | 3 | 2 | - | [docs/ch01](docs/ch01_image_color.md) |
| [ch02_geometry_roi](chapters/ch02_geometry_roi/README.md) | 기하 변환과 ROI 처리 | 3 | 2 | - | [docs/ch02](docs/ch02_geometry_roi.md) |
| [ch03_histogram_filter](chapters/ch03_histogram_filter/README.md) | 히스토그램·필터링·이진화 | 4 | 2 | - | [docs/ch03](docs/ch03_histogram_filter.md) |
| [ch04_edge_contour_video](chapters/ch04_edge_contour_video/README.md) | 엣지·모폴로지·컨투어·비디오 | 4 | 2 | 1 | [docs/ch04](docs/ch04_edge_contour_video.md) |
| [ch05_dataset_format_eda](chapters/ch05_dataset_format_eda/README.md) | 비전 데이터셋 포맷과 EDA | 3 | 2 | - | [docs/ch05](docs/ch05_dataset_format_eda.md) |
| [ch06_augmentation_pipeline](chapters/ch06_augmentation_pipeline/README.md) | 데이터 증강 파이프라인 | 2 | 2 | 1 | [docs/ch06](docs/ch06_augmentation_pipeline.md) |

## 웹 PPT (GitHub Pages)

- **라이브 홈 포털**: https://yojulab.github.io/learn_cv_preprocessing/ ([docs/index.html](docs/index.html))
- **입문 프롤로그 (4장)**: [docs/prologue.html](docs/prologue.html)
- **메인 강의 본편 (3 Parts · 6 Chapters · 32장)**: [docs/lecture.html](docs/lecture.html)

## 빠른 실행 가이드 (Headless 안전)

| 단계 | 명령 | 설명 |
| :--- | :--- | :--- |
| 1. 샘플 생성 | `python data/generate_samples.py` | 저조도 부품·계기판·3초 동영상·VOC/COCO/YOLO 생성 |
| 2. 린트 검사 | `ruff check .` | PEP 8 및 정적 오류 점검 |
| 3. 통합 검증 | `pytest -v` | 샘플 생성·노트북 1:1·GUI 차단·전 스크립트 실행 검증 |

## 디렉터리 안내

| 경로 | 역할 |
| :--- | :--- |
| [chapters/](chapters/README.md) | Book 2 전체 6개 챕터 실습 코드 및 단계별 README |
| [docs/](docs/README.md) | Ch.1~Ch.6 상세 이론·실습 Markdown 교안 |
| [shared/](shared/README.md) | 공통 경로/시드 설정 및 헤드리스 시각화 헬퍼 |
| [data/](data/README.md) | 합성 샘플 데이터 생성기 안내 |
| [dockers/](dockers/README.md) | Part 2 공통 Docker Compose 실행 가이드 |
| [etc/](etc/README.md) | 기존 레거시 코드·챕터·데이터 보관소 |

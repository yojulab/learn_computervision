# 이미지 전처리 & 컴퓨터 비전 기초 (`learn_cv_preprocessing`)

> **AI 엔지니어 취업 준비생 대상 실전 강의 실습 저장소 & 교안 · GitHub Pages 웹 PPT**  
> 영상 구조·색공간 → 기하 변환·ROI → 히스토그램·필터링·이진화 → 엣지·컨투어·비디오 스트림 → 데이터셋 포맷·EDA → AlbumentationsX 증강 파이프라인까지 **단일 저장소 완주 구조**로 구성했습니다.

- **웹 PPT (GitHub Pages)**: [홈 포털](https://yojulab.github.io/learn_cv_preprocessing/) · [프롤로그 (4장)](https://yojulab.github.io/learn_cv_preprocessing/prologue.html) · [메인 강의 (32장)](https://yojulab.github.io/learn_cv_preprocessing/lecture.html) · [발표자 창](https://yojulab.github.io/learn_cv_preprocessing/presenter.html)
- **도메인 컨텍스트**: 스마트 제조 부품 외관 검사(`part_lowlight.png`), 기울어진 설비 계기판 보정(`tilted_gauge.png`), 저조도 공정 CCTV 프레임 정제(`conveyor_3s.mp4`)
- **주요 기술 스택**: OpenCV (`opencv-python-headless`) · NumPy · AlbumentationsX (`pip install albumentationsx`, `import albumentations as A`) · Matplotlib · PyYAML · Jupytext · Ruff · Pytest
- **이전 저장소 자산**: 재편 이전 챕터·공유 유틸리티·샘플 데이터는 [`etc/README.md`](./etc/README.md)에 안전하게 아카이브했습니다.

---

## 1. 전체 학습 아키텍처

```mermaid
flowchart LR
    C1["Ch.1 영상 구조와 색공간"] --> C2["Ch.2 기하 변환과 ROI"]
    C2 --> C3["Ch.3 히스토그램·필터·이진화"]
    C3 --> C4["Ch.4 엣지·컨투어·비디오"]
    C4 --> C5["Ch.5 데이터셋 포맷·EDA"]
    C5 --> C6["Ch.6 증강 파이프라인"]
```

```mermaid
flowchart TD
    L1["L1_intro: .py + .ipynb (Colab 단독 실행)"] --> L2["L2_practice: .py 전용 (shared 모듈화·CLI)"]
    L2 --> L3["L3_advanced: .py 전용 (멀티스레드·결정론적 감사)"]
```

---

## 2. 표준 디렉터리 구조 및 허브 문서

| 경로 | 허브 안내 | 역할 |
| :--- | :--- | :--- |
| `chapters/` | [chapters/README.md](./chapters/README.md) | `ch01`~`ch06` 및 하위 `L1_intro`/`L2_practice`/`L3_advanced` 전체 코드 |
| `docs/` | [docs/README.md](./docs/README.md) | `ch01`~`ch06` 상세 교안, 시각화(`viz/`), GitHub Pages 웹 PPT |
| `shared/` | [shared/README.md](./shared/README.md) | 공통 경로/시드 설정(`config.py`), 헤드리스 시각화(`viz_utils.py`) |
| `data/` | [data/README.md](./data/README.md) | 합성 샘플 데이터 생성기(`generate_samples.py`) 및 `samples/` |
| `dockers/` | [dockers/README.md](./dockers/README.md) | standalone `Dockerfile` + Part 2 공통 `docker-compose.yml` |
| `etc/` | [etc/README.md](./etc/README.md) | 재편 이전 챕터·공유 유틸리티·보조 데이터 아카이브 |
| `tests/` | [tests/test_dod.py](./tests/test_dod.py) | 샘플 생성/노트북 1:1/README 다이어그램/웹 PPT/전 스크립트 DoD 검증 |

---

## 3. 챕터별 교안 및 실습 코드 맵

| 챕터 | 챕터 안내 (`README.md`) | 교안 (`docs/`) | `L1_intro/` (`.py`+`.ipynb`) | `L2_practice/` (`.py`) | `L3_advanced/` (`.py`) |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **Ch.1** | [ch01_image_color](./chapters/ch01_image_color/README.md) | [교안](./docs/ch01_image_color.md) | [3쌍](./chapters/ch01_image_color/L1_intro/README.md) | [2개](./chapters/ch01_image_color/L2_practice/README.md) | - |
| **Ch.2** | [ch02_geometry_roi](./chapters/ch02_geometry_roi/README.md) | [교안](./docs/ch02_geometry_roi.md) | [3쌍](./chapters/ch02_geometry_roi/L1_intro/README.md) | [2개](./chapters/ch02_geometry_roi/L2_practice/README.md) | - |
| **Ch.3** | [ch03_histogram_filter](./chapters/ch03_histogram_filter/README.md) | [교안](./docs/ch03_histogram_filter.md) | [4쌍](./chapters/ch03_histogram_filter/L1_intro/README.md) | [2개](./chapters/ch03_histogram_filter/L2_practice/README.md) | - |
| **Ch.4** | [ch04_edge_contour_video](./chapters/ch04_edge_contour_video/README.md) | [교안](./docs/ch04_edge_contour_video.md) | [4쌍](./chapters/ch04_edge_contour_video/L1_intro/README.md) | [2개](./chapters/ch04_edge_contour_video/L2_practice/README.md) | [멀티스레드 리더](./chapters/ch04_edge_contour_video/L3_advanced/README.md) |
| **Ch.5** | [ch05_dataset_format_eda](./chapters/ch05_dataset_format_eda/README.md) | [교안](./docs/ch05_dataset_format_eda.md) | [3쌍](./chapters/ch05_dataset_format_eda/L1_intro/README.md) | [2개](./chapters/ch05_dataset_format_eda/L2_practice/README.md) | - |
| **Ch.6** | [ch06_augmentation_pipeline](./chapters/ch06_augmentation_pipeline/README.md) | [교안](./docs/ch06_augmentation_pipeline.md) | [2쌍](./chapters/ch06_augmentation_pipeline/L1_intro/README.md) | [2개](./chapters/ch06_augmentation_pipeline/L2_practice/README.md) | [결정론적 증강 감사](./chapters/ch06_augmentation_pipeline/L3_advanced/README.md) |

---

## 4. 설치 및 실행 가이드

### 의존성 설치 & 합성 샘플 생성 (Headless 안전)
```bash
pip install -r requirements.txt
python data/generate_samples.py
```

### Jupytext 변환 및 자동 검증 (DoD)
```bash
ruff check .
jupytext --to ipynb chapters/ch*/L1_intro/*.py
python -m compileall -q shared data chapters tests
pytest -v
```

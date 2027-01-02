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

### 기술 도입 이유 · 실무 분야 및 단계별 한계 극복 흐름

| 챕터 | 사용 이유 및 적용 분야·업무 예시 | 이전 단계의 미해결 한계 | 본 챕터의 해결점 | 남은 한계 · 다음 연결 |
| :--- | :--- | :--- | :--- | :--- |
| **Ch.01** 영상 구조와 색공간 | 조명 변화가 큰 제조 외관 검사·컬러 부품 선별에서 안정적으로 색상 영역을 분리하기 위해 사용 | RGB 원본만으로는 밝기(조명)와 색상이 섞여 시각화 반전(BGR↔RGB)·조명 편차 오탐 발생 | `(H,W,C)`/`uint8` 구조 정립, BT.601 Grayscale, HSV/LAB 분해 및 빨강 양끝 구간 `inRange` 마스킹 | 기하 기울기·카메라 원근 왜곡·크기 불일치는 미해결 → **Ch.02**로 연결 |
| **Ch.02** 기하 변환과 ROI | 물류 라벨·설비 계기판 원근 보정과 딥러닝 입력 규격(`224×224`) 정렬을 위해 사용 | 색상만 맞춰도 기울어진 계기판·강제 리사이즈 찌그러짐으로 OCR·탐지 성능 급락 | `INTER_AREA`/`CUBIC`/`NEAREST` 보간법, Letterbox 비율 유지, 3점 Affine·4점 Homography 정면 보정 | 저조도·반사광·센서 노이즈로 어두운 표면 결함이 묻힘 → **Ch.03**으로 연결 |
| **Ch.03** 히스토그램·필터·이진화 | 저조도 생산 라인 품질 보정 및 금속 반사광 환경의 전경·결함 분리를 위해 사용 | 단순 밝기 덧셈(`uint8` 오버플로)·전역 HE 과포화·단일 임계값으로는 그림자·노이즈 대응 불가 | 포화 연산, LAB L-채널 CLAHE, Median/Bilateral 엣지 보존 필터, Otsu/Adaptive 이진화 | 픽셀 이진화만으로는 끊어진 결함 외곽 연결·ROI 추출·영상 스트림 처리 불가 → **Ch.04**로 연결 |
| **Ch.04** 엣지·컨투어·비디오 | PCB/금속 미세 스크래치 후보 ROI 자동 크롭 및 컨베이어 CCTV 프레임 드롭 방지를 위해 사용 | 정지 이미지 필터 결과만으로는 결함 좌표화·중복 정적 프레임 제거·실시간 I/O 병목 해결 불가 | Sobel/Scharr/Canny, Open/Close/Blackhat, Contour 면적 필터링, 모션 샘플링·Producer-Consumer 큐 | 규칙 기반 검출은 복잡 결함 일반화가 어렵고, 딥러닝 학습용 라벨 규격·검수 부재 → **Ch.05**로 연결 |
| **Ch.05** 데이터셋 포맷·EDA | 객체 탐지(YOLO 등) 학습 투입 전 VOC/COCO/YOLO 규격 통합 및 불량 라벨 차단을 위해 사용 | 라벨 포맷 혼재(1-based vs 0-based), 누락·초소형·경계 이탈 박스로 학습 오류·오학습 발생 | 3대 포맷 상호 파싱, 경계 Clip 포함 COCO→YOLO 변환(`data.yaml`), 4대 결함 자동 EDA 리포트 | 데이터 양 부족·조명/각도 편차와 학습용 텐서 정규화·재현성 미해결 → **Ch.06**으로 연결 |
| **Ch.06** 증강 파이프라인 | 소량 제조 결함 데이터 확장, BBox 밀림 없는 AlbumentationsX 증강 및 MLOps 재현성 확보를 위해 사용 | 이미지만 수동 회전·반전하면 정답 박스가 허공에 남고, 시드 미고정 시 팀별 결과 불일치 | ImageNet 표준화·NCHW 텐서 변환, `min_visibility` BBox 동기화, E2E 배치 러너·SHA-256 시드 감사 | 본 과정은 전처리/데이터 단계까지 다루며 모델 학습·추론 서빙은 후속 저장소(`learn_dl_cnn_core` → `learn_detection_tracking` → `learn_optimization_mlops`)로 연결 |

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

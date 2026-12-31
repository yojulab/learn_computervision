# Part 2-1. 이미지 전처리 (Computer Vision Preprocessing)

> **입문 기초(`ch00`) → Stage A 고전 기술(`ch01`~`ch03`) → Stage B 최신 실무(`ch04`~`ch06`)** 순서로 구성된 실습 저장소입니다.  
> 모든 챕터는 난수 메모리 배열 대신 **`data/`의 실제 이미지·산업 비전 파일**(`data/images/`, `raw_8bit/`, `raw_16bit/`, `annotations/`, `shards/`)을 읽어 실행되며, **`PYTHONPATH` 없이도 Docker·로컬·VS Code·Jupyter 어디서나 즉시 동작**합니다.

## 1. 표준 폴더 구조

```text
learn_computervision/
├── .env.example
├── .gitignore
├── .vscode/              # settings.json, extensions.json, launch.json
├── README.md
├── pyproject.toml
├── requirements.txt      # pip/uv 설치용 의존성 목록
├── chapters/             # ch00(입문 기초) -> ch01~ch03(고전) -> ch04~ch06(최신)
├── data/                 # images/(이관), raw_8bit/, raw_16bit/, annotations/, shards/, outputs/
├── dockers/              # 파트 공통 Docker 스택 (part2_dl_app)
├── shared/               # env_config.py, cv_backend.py, dataset_hub.py
└── etc/                  # legacy_codes/ 아카이브 및 보조 메모 (etc/README.md 참고)
```

## 2. 전체 강의 흐름 및 타 저장소 상호 연계

```mermaid
flowchart LR
    CH00["ch00 (입문): 영상 물리·표본화·양자화·엠보싱"] --> CH01["ch01: 색공간 · 4종 필터 · CLAHE · 이진화"]
    CH01 --> CH02["ch02: Canny · Hough 직선 · 모폴로지 · RANSAC"]
    CH02 --> CH03["ch03: 고전 증강 · VOC ROI · 불균형 리샘플링"]
    CH03 --> CH04["ch04: 16-bit HDR · TensorCompose · Haar/NLM"]
    CH04 --> CH05["ch05: SAM 프롬프트 · LightGlue · Letterbox"]
    CH05 --> CH06["ch06: Mosaic/CutMix · 라벨 검증 · WebDataset"]
    CH00 -. "상호 연계" .-> OCV00["learn_opencv/ch00: Mat·ROI·Bitwise·VideoCapture"]
    CH02 -. "상호 연계" .-> OCV01["learn_opencv/ch01: Contour·차선 Hough·Haar·CamShift"]
```

## 3. 챕터 구성 (7개 챕터)

| 단계 | 번호 | 디렉터리 | 핵심 실습 데이터 (`data/`) | 핵심 구현 내용 |
| :---: | :---: | :--- | :--- | :--- |
| **입문 기초** | `ch00` | [ch00_foundation_digital_image_and_kernels](./chapters/ch00_foundation_digital_image_and_kernels/README.md) | `images/Edge_detection_betweenPixel_01~02.png`, `raw_8bit/pcb_uneven_light.png` | RGB→Y 휘도, $I=L\times R$, 동시대비 착시, 나이퀴스트 표본화/에일리어싱, 양자화 PSNR, 엠보싱·카툰 합성곱(`legacy_codes/` 통합) |
| **Stage A (고전)** | `ch01` | [ch01_classic_color_filter_binarization](./chapters/ch01_classic_color_filter_binarization/README.md) | `raw_8bit/pcb_uneven_light.png` | RGB/BGR/Gray/HSV/CIE-LAB, Mean/Gaussian/Median/Bilateral, HE/CLAHE, Otsu/Adaptive |
| **Stage A (고전)** | `ch02` | [ch02_classic_edge_morphology_homography](./chapters/ch02_classic_edge_morphology_homography/README.md) | `raw_8bit/defect_plate.png`, `images/lines.png`, `tilted_nameplate.png`, `nameplate_corners.json` | Sobel/Laplacian/Canny, **Hesse `(ρ,θ)` Hough 직선 검출**, 모폴로지, Contour 특징, Harris+BRIEF, DLT+RANSAC |
| **Stage A (고전)** | `ch03` | [ch03_classic_augmentation_labeling_balance](./chapters/ch03_classic_augmentation_labeling_balance/README.md) | `raw_8bit/pcb_uneven_light.png`, `voc_sample.xml`, `coco_instances.json` | Flip/Rotate/Crop/Jitter/Noise, LabelImg VOC XML ROI 크롭, 클래스 불균형 리샘플링 |
| **Stage B (최신)** | `ch04` | [ch04_modern_tensor_denoising_pipeline](./chapters/ch04_modern_tensor_denoising_pipeline/README.md) | `raw_16bit/industrial_hdr_16bit.png`, `raw_8bit/pcb_uneven_light.png` | 16-bit HDR 백분위+로그/감마 톤매핑, `TensorCompose`, Haar 웨이브릿 / NLM, PSNR/SSIM |
| **Stage B (최신)** | `ch05` | [ch05_modern_foundation_roi_deepmatch_letterbox](./chapters/ch05_modern_foundation_roi_deepmatch_letterbox/README.md) | `raw_8bit/defect_plate.png`, `raw_8bit/tilted_nameplate.png` | Contour vs SAM 프롬프트 ROI, LightGlue 스타일 Sinkhorn 매칭, `LetterboxTransform` |
| **Stage B (최신)** | `ch06` | [ch06_modern_sync_aug_validation_webdataset](./chapters/ch06_modern_sync_aug_validation_webdataset/README.md) | `coco_instances.json`, `yolo_labels/*.txt`, `auto_label_candidates.jsonl`, `industrial_shard_000.tar` | Mosaic/MixUp/CutMix 동기화, COCO/YOLO 검증, 엔트로피 트리아지·중복 제거, WebDataset 스트리밍 |

## 4. `learn_computervision` ↔ `learn_opencv` 상호 연계 학습 맵

| 주제 | `learn_computervision` (Part 2-1: 원리·전처리) | `learn_opencv` (Part 2-4: 검출·트래킹 응용) |
| :--- | :--- | :--- |
| 영상 표현·기본 연산 | `ch00` (물리 모델 $I=L\times R$, 표본화/양자화, 2D 합성곱) | `ch00` (`Mat`, 채널, ROI, 도형, Bitwise, `VideoCapture`) |
| 에지·직선 검출 | `ch02` (Canny NMS, Hesse `(ρ,θ)` Hough 직선, `lines.png`) | `ch01` (Contour 도형 분류, 도로 차선 ROI+`HoughLinesP`) |
| 색공간·임계처리 | `ch01` (HSV/LAB, CLAHE, Otsu/Adaptive) | `ch01` (HSV `inRange` + MeanShift/CamShift 단일 추적) |
| 객체 정합·모션 추적 | `ch02`, `ch05` (Homography, RANSAC, 특징점 매칭) | `ch02`~`ch05` (SORT, BoT-SORT Affine CMC, HOTA) |

## 5. 설치 및 실행 가이드

### 의존성 설치 (`requirements.txt`)
```bash
pip install -r requirements.txt
# 또는 uv 사용 시
uv pip install -r requirements.txt
```

### 파트 공통 Docker 컨테이너 실행 (`part2_dl_app`)
상세 가이드는 [`dockers/README.md`](./dockers/README.md)를 참고하세요.
```bash
# [최초 1회 설치] PART2 공통 컨테이너 (part2_dl_app, 볼륨 part2_dl_apps:/apps)
cd dockers
./run.sh --profile app up -d --build
./run.sh test learn_computervision
```

### 로컬 직접 실행 & 테스트 (`PYTHONPATH` 불필요)
```bash
python -m shared.dataset_hub
python chapters/ch00_foundation_digital_image_and_kernels/01_beginner.py
python chapters/ch00_foundation_digital_image_and_kernels/02_expert.py
pytest chapters -v
```

### 챕터별 기능 단위 실습 (`step01_*.py` ~ `step04_*.py`)
모든 챕터(`ch00`~`ch06`)에는 기존 통합 스크립트(`01_beginner.py`, `02_expert.py`, `lab_minimal.ipynb`)와 별도로 **한국어 개념 주석과 수식 설명이 포함된 4개의 단독 실행 스크립트(`step01_*.py` ~ `step04_*.py`)** 가 함께 제공됩니다. 각 파일은 `run_step()` 함수를 노출하며 단독 실행 및 `pytest` 자동 검증을 지원합니다.

```bash
# 예: ch04~ch06 개별 기능 단독 실행
python chapters/ch04_modern_tensor_denoising_pipeline/step01_hdr_16bit_tonemapping.py
python chapters/ch05_modern_foundation_roi_deepmatch_letterbox/step02_lightglue_sinkhorn_matching.py
python chapters/ch06_modern_sync_aug_validation_webdataset/step04_webdataset_tar_streaming.py
```

> 기존 `codes/*.py` 스크립트와 기타 참고 메모는 [`etc/README.md`](./etc/README.md) 및 `etc/legacy_codes/`에 정리되어 있습니다.

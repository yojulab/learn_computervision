# Part 2-1. 이미지 전처리 (Computer Vision Preprocessing)

> **입문자 초(`ch01`) → 입문자 중(`ch02`) → 입문자 상(`ch03`, 구 `ch00`) → Stage A 고전 기술(`ch04`~`ch06`) → Stage B 최신 실무(`ch07`~`ch09`)** 순서로 구성된 실습 저장소입니다.  
> 모든 챕터는 `ch01_*`부터 시작하며, **`01_beginner.py` · `02_expert.py` · `lab_minimal.ipynb`**에 더해 **4개의 세부 기능 단독 실행 파일(`step01_*.py` ~ `step04_*.py`, 한글 상세 주석 + `cv2.imshow()`/`matplotlib` 시각화)**을 제공합니다.

## 1. 표준 폴더 구조

```text
learn_computervision/
├── .env.example
├── .gitignore
├── .vscode/              # settings.json, extensions.json, launch.json
├── README.md
├── pyproject.toml
├── requirements.txt      # opencv-python>=4.10,<5.0 + matplotlib>=3.8 포함
├── chapters/             # ch01(초) -> ch02(중) -> ch03(상) -> ch04~ch06(고전) -> ch07~ch09(최신)
├── data/                 # images/, raw_8bit/, raw_16bit/, annotations/, shards/, outputs/
├── dockers/              # 파트 공통 Docker 스택 (part2_dl_app, procps + OpenGL/X11 GUI 지원)
├── shared/               # env_config.py, cv_backend.py(show_image/plot_and_show_panels), dataset_hub.py
└── etc/                  # legacy_codes/ 아카이브 및 보조 메모 (etc/README.md 참고)
```

## 2. 챕터 구성 (9개 챕터 × 4개 세부 기능 = 36개 `step*.py`)

| 단계 | 번호 | 디렉터리 | 핵심 실습 데이터 (`data/`) | 핵심 구현 내용 |
| :---: | :---: | :--- | :--- | :--- |
| **입문자 초** | `ch01` | [ch01_beginner_low_image_io_and_pixel_canvas](./chapters/ch01_beginner_low_image_io_and_pixel_canvas/README.md) | `raw_8bit/pcb_uneven_light.png`, `images/Edge_detection_betweenPixel_01.png` | 이미지 I/O, `shape`/`dtype`, BGR↔RGB 반전 `imshow()`, `(x,y)`/`[y,x]` ROI 반전, 캔버스 도형·5종 패딩, 다중 패널 그리드 |
| **입문자 중** | `ch02` | [ch02_beginner_mid_arithmetic_hist_and_legacy_filters](./chapters/ch02_beginner_mid_arithmetic_hist_and_legacy_filters/README.md) | `raw_8bit/pcb_uneven_light.png`, `defect_plate.png` | 포화 연산/오버플로우, `scaleAdd`/`addWeighted`, 256빈 히스토그램·스트레칭, `legacy_codes/embossings.py`·`blurrings_median.py` 원형 재현 |
| **입문자 상** | `ch03` | [ch03_beginner_high_digital_image_and_kernels](./chapters/ch03_beginner_high_digital_image_and_kernels/README.md) | `images/Edge_detection_betweenPixel_01~02.png`, `raw_8bit/pcb_uneven_light.png` | RGB→Y 휘도, $I=L\times R$, 동시대비 착시, 나이퀴스트 표본화/에일리어싱, 양자화 PSNR, 엠보싱·카툰 합성곱 *(구 `ch00` 내용 유지)* |
| **Stage A (고전)** | `ch04` | [ch04_classic_color_filter_binarization](./chapters/ch04_classic_color_filter_binarization/README.md) | `raw_8bit/pcb_uneven_light.png` | RGB/BGR/Gray/HSV/CIE-LAB, Mean/Gaussian/Median/Bilateral, HE/CLAHE, Otsu/Adaptive |
| **Stage A (고전)** | `ch05` | [ch05_classic_edge_morphology_homography](./chapters/ch05_classic_edge_morphology_homography/README.md) | `raw_8bit/defect_plate.png`, `images/lines.png`, `tilted_nameplate.png`, `nameplate_corners.json` | Sobel/Laplacian/Canny, Hesse `(ρ,θ)` Hough 직선 검출, 모폴로지, Contour 특징, Harris+BRIEF, DLT+RANSAC |
| **Stage A (고전)** | `ch06` | [ch06_classic_augmentation_labeling_balance](./chapters/ch06_classic_augmentation_labeling_balance/README.md) | `raw_8bit/pcb_uneven_light.png`, `voc_sample.xml`, `coco_instances.json` | Flip/Rotate/Crop/Jitter/Noise, LabelImg VOC XML ROI 크롭, 클래스 불균형 리샘플링 |
| **Stage B (최신)** | `ch07` | [ch07_modern_tensor_denoising_pipeline](./chapters/ch07_modern_tensor_denoising_pipeline/README.md) | `raw_16bit/industrial_hdr_16bit.png`, `raw_8bit/pcb_uneven_light.png` | 16-bit HDR 백분위+로그/감마 톤매핑, `TensorCompose`, Haar 웨이브릿 / NLM, PSNR/SSIM |
| **Stage B (최신)** | `ch08` | [ch08_modern_foundation_roi_deepmatch_letterbox](./chapters/ch08_modern_foundation_roi_deepmatch_letterbox/README.md) | `raw_8bit/defect_plate.png`, `raw_8bit/tilted_nameplate.png` | Contour vs SAM 프롬프트 ROI, LightGlue 스타일 Sinkhorn 매칭, `LetterboxTransform` |
| **Stage B (최신)** | `ch09` | [ch09_modern_sync_aug_validation_webdataset](./chapters/ch09_modern_sync_aug_validation_webdataset/README.md) | `coco_instances.json`, `yolo_labels/*.txt`, `auto_label_candidates.jsonl`, `industrial_shard_000.tar` | Mosaic/MixUp/CutMix 동기화, COCO/YOLO 검증, 엔트로피 트리아지·중복 제거, WebDataset 스트리밍 |

## 3. Windows OS에서 `cv2.imshow()` · `matplotlib` 시각화 사용법

- Part 2 공통 컨테이너(`part2_dl_app`)에는 **`procps`**(Antigravity IDE 연동), **`libgl1`, `libglib2.0-0`, `libsm6`, `libxext6`, `libxrender1`, X11/XCB**, **`opencv-python`**, **`matplotlib`**가 기본 설치되어 있습니다.
- Windows에서 **VcXsrv(XLaunch)** 실행 시 `Disable access control` 체크 후 기본값(`DISPLAY=host.docker.internal:0.0`)으로 바로 `cv2.imshow()` 창을 볼 수 있으며, X 서버가 꺼져 있으면 크래시 없이 `data/outputs/*.png`로 저장됩니다.
- 상세 설정: [`dockers/README.md`](./dockers/README.md)

## 4. 설치 및 실행 가이드

```bash
# [최초 1회 설치] PART2 공통 컨테이너 (part2_dl_app)
cd dockers
./run.sh --profile app up -d --build
./run.sh test learn_computervision

# 개별 세부 기능 실행 (PYTHONPATH 불필요)
python chapters/ch01_beginner_low_image_io_and_pixel_canvas/step01_imread_shape_and_bgr_rgb_imshow.py
python chapters/ch02_beginner_mid_arithmetic_hist_and_legacy_filters/step03_legacy_dual_embossing_max.py
python chapters/ch03_beginner_high_digital_image_and_kernels/02_expert.py

# 전체 회귀 테스트
pytest chapters -v
```

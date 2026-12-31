# Part 2-1. 이미지 전처리 (Computer Vision Preprocessing)

> **Stage A (고전 기술 `ch01`~`ch03`) → Stage B (최신 실무 `ch04`~`ch06`)** 순서로 구성된 실습 저장소입니다.  
> 모든 챕터는 난수 메모리 배열 대신 **`data/`의 실제 산업 비전 파일**(8-bit RGB, 16-bit HDR PNG, Pascal VOC XML, COCO JSON, YOLO TXT, JSONL, WebDataset `.tar`)을 읽어 실행되며, **`PYTHONPATH` 없이도 Docker·로컬·VS Code·Jupyter 어디서나 즉시 동작**합니다.

## 1. 전체 강의 흐름 아키텍처

```mermaid
flowchart LR
    subgraph A["Stage A: 고전 기술 (ch01 ~ ch03)"]
        CH01["ch01: 색공간 · 4종 필터 · CLAHE · 이진화"] --> CH02["ch02: Canny · 모폴로지 · Contour · RANSAC"]
        CH02 --> CH03["ch03: 고전 증강 · VOC ROI · 불균형 리샘플링"]
    end
    subgraph B["Stage B: 최신 실무 (ch04 ~ ch06)"]
        CH04["ch04: 16-bit HDR · TensorCompose · Haar/NLM"] --> CH05["ch05: SAM 프롬프트 · LightGlue · Letterbox"]
        CH05 --> CH06["ch06: Mosaic/CutMix · 라벨 검증 · WebDataset"]
    end
    CH03 --> CH04
```

## 2. 챕터 구성 (6개 챕터 · 12개 세션 완주)

| 단계 | 번호 | 디렉터리 | 대응 세션 | 핵심 실습 데이터 | 핵심 구현 내용 |
| :---: | :---: | :--- | :---: | :--- | :--- |
| **Stage A (고전)** | `ch01` | [ch01_classic_color_filter_binarization](./chapters/ch01_classic_color_filter_binarization/README.md) | A1 · A2 · A3 | `pcb_uneven_light.png` | RGB/BGR/Gray/HSV/CIE-LAB, Mean/Gaussian/Median/Bilateral, HE/CLAHE, Otsu/Adaptive |
| **Stage A (고전)** | `ch02` | [ch02_classic_edge_morphology_homography](./chapters/ch02_classic_edge_morphology_homography/README.md) | A4 · A5 | `defect_plate.png`, `tilted_nameplate.png`, `nameplate_corners.json` | Sobel/Laplacian/Canny, 모폴로지, Contour 특징, 왜곡 보정, Harris+BRIEF, DLT+RANSAC |
| **Stage A (고전)** | `ch03` | [ch03_classic_augmentation_labeling_balance](./chapters/ch03_classic_augmentation_labeling_balance/README.md) | A6 | `pcb_uneven_light.png`, `voc_sample.xml`, `coco_instances.json` | Flip/Rotate/Crop/Jitter/Noise, LabelImg VOC XML ROI 크롭, 클래스 불균형 리샘플링 |
| **Stage B (최신)** | `ch04` | [ch04_modern_tensor_denoising_pipeline](./chapters/ch04_modern_tensor_denoising_pipeline/README.md) | B1 · B2 | `industrial_hdr_16bit.png`, `pcb_uneven_light.png` | 16-bit HDR 백분위+로그/감마 톤매핑, `TensorCompose`, Haar 웨이브릿 / NLM, PSNR/SSIM |
| **Stage B (최신)** | `ch05` | [ch05_modern_foundation_roi_deepmatch_letterbox](./chapters/ch05_modern_foundation_roi_deepmatch_letterbox/README.md) | B3 · B4 | `defect_plate.png`, `tilted_nameplate.png` | Contour vs SAM 프롬프트 ROI, LightGlue 스타일 Sinkhorn 매칭, `LetterboxTransform` |
| **Stage B (최신)** | `ch06` | [ch06_modern_sync_aug_validation_webdataset](./chapters/ch06_modern_sync_aug_validation_webdataset/README.md) | B5 · B6 | `coco_instances.json`, `yolo_labels/*.txt`, `auto_label_candidates.jsonl`, `industrial_shard_000.tar` | Mosaic/MixUp/CutMix 동기화, COCO/YOLO 검증, 엔트로피 트리아지·중복 제거, WebDataset 스트리밍 |

## 3. 실습 데이터셋 (`data/`)

상세 스펙과 의도된 노이즈·오류 항목은 [`data/README.md`](./data/README.md)에서 확인할 수 있습니다.

- `data/raw_8bit/`: `pcb_uneven_light.png`, `defect_plate.png`, `tilted_nameplate.png`
- `data/raw_16bit/`: `industrial_hdr_16bit.png` (`uint16` HDR 센서 영상)
- `data/annotations/`: `nameplate_corners.json`, `voc_sample.xml`, `coco_instances.json`, `yolo_labels/*.txt`(오염 샘플 포함), `auto_label_candidates.jsonl`
- `data/shards/`: `industrial_shard_000.tar` (WebDataset 규격 스트리밍 샤드)
- `data/outputs/`: 각 챕터 `02_expert.py` 실행 시 자동 저장되는 비교 그리드 PNG (`.gitignore` 제외)

데이터 재생성:
```bash
python -m shared.dataset_hub
```

## 4. 4가지 실행 방식 가이드

### ① Docker 컨테이너 실행 (권장)
```bash
cd dockers
./run.sh --profile app up -d --build
./run.sh exec app pytest chapters -v
./run.sh exec app python chapters/ch01_classic_color_filter_binarization/01_beginner.py
./run.sh exec app python chapters/ch01_classic_color_filter_binarization/02_expert.py
```

### ② 로컬 Python 직접 실행 (`PYTHONPATH` 불필요)
```bash
# 모든 01_beginner.py / 02_expert.py는 저장소 루트를 자동 탐색합니다.
python chapters/ch01_classic_color_filter_binarization/01_beginner.py
python chapters/ch01_classic_color_filter_binarization/02_expert.py
python chapters/ch06_modern_sync_aug_validation_webdataset/02_expert.py
```

### ③ VS Code 런처 및 최소본 Jupyter Notebook
- `.vscode/launch.json` → **Run Current Chapter Script (python)** 또는 **Pytest: All Chapters** 선택
- 각 챕터 폴더의 `lab_minimal.ipynb`(4셀)를 열어 입문(`01_beginner.py`)과 심화(`02_expert.py`) 결과를 한 화면에서 비교 실행

### ④ 전체 회귀 테스트 (`pytest`)
```bash
pytest chapters -v
```

> `opencv-python-headless`가 설치되지 않은 최소 환경에서도 `shared/cv_backend.py`가 자동으로 NumPy/SciPy/Pillow 백엔드로 전환하여 모든 챕터가 동일하게 실행됩니다.

<!-- PART-DOCKER-GUIDE:START -->
> **파트 공통 Docker 안내 (`part2_dl_app`)**: 상세 가이드는 [`dockers/README.md`](./dockers/README.md)를 참고하세요.

```bash
# [최초 1회 설치] PART2 공통 컨테이너 (part2_dl_app, 볼륨 part2_dl_apps:/apps)
cd dockers
./run.sh --profile app up -d --build
./run.sh test learn_computervision
```
<!-- PART-DOCKER-GUIDE:END -->

---

## Legacy / Reference Archive

# learn_computervision

| 분류 | 주제             | 설명 | 코드                                                       | 참조 |
| ---- | ---------------- | ---- | ---------------------------------------------------------- | ---- |
|      | blurrings_median |      | [py](./codes/blurrings_median.py)                          |      |
|      | embossing        |      | [py](./codes/embossings.py)                                |      |
|      | Hough transform  |      | [py](./codes/detect_straightlines_using_houghtransform.py) |      |

## midjourny
- /imagine prompt kusama yayoi style artwork, beautiful woman writer a poet on the desk, in the cozy study room with large window, 1980s fashion, winter day, large patterns, graphic flower, complex, smooth, denoise, --ar 3:2 - V 4 --q 2

# Part 2-1. 이미지 전처리 (Computer Vision Preprocessing)

오프라인 NumPy/SciPy/Pillow 기반 이미지 전처리 및 데이터 중심 비전 파이프라인 실습 저장소

> 고전 색공간·필터링·호모그래피부터 16-bit 텐서 복원·데이터 중심 증강까지 오프라인 NumPy/SciPy/Pillow 실습

## 전체 커리큘럼 아키텍처

```mermaid
flowchart LR
    CH01["ch01: 색공간 · 필터 · 이진화"] --> CH02["ch02: 엣지 · 모폴로지 · 호모그래피"]
    CH02 --> CH03["ch03: 16-bit 텐서 · 복원 · Letterbox"]
    CH03 --> CH04["ch04: 동기 증강 · 트리아지 · 클리닝"]
```

## Docker 3단계 빠른 시작

```bash
cd dockers
./run.sh --profile app up -d --build
./run.sh exec app pytest chapters -v
```

## 학습 모드 가이드 (`01_beginner.py` / `02_expert.py` / `lab_minimal.ipynb`)

- **`01_beginner.py`**: 40~70줄 내외의 최소 동작 코드로 핵심 알고리즘 직관을 빠르게 익힙니다.
- **`02_expert.py`**: Pydantic 설정 검증, 벡터화/배치 처리, 정량 평가 지표 및 예외 처리가 포함된 실무형 구현입니다.
- **`lab_minimal.ipynb`**: 입문과 심화 실행 결과를 한 화면에서 비교하는 경량 노트북입니다.

## 챕터 구성

| 번호 | 디렉터리 | 주제 |
| --- | --- | --- |
| `ch01` | [ch01_classic_color_filter_binarization](./chapters/ch01_classic_color_filter_binarization/README.md) | 고전 색공간 변환, 공간 필터링 및 이진화 |
| `ch02` | [ch02_classic_edge_morphology_homography](./chapters/ch02_classic_edge_morphology_homography/README.md) | 엣지 검출, 모폴로지 연산 및 호모그래피 정합 |
| `ch03` | [ch03_modern_tensor_pipeline_restoration](./chapters/ch03_modern_tensor_pipeline_restoration/README.md) | 현대 텐서 파이프라인, 영상 복원 및 Letterbox 역변환 |
| `ch04` | [ch04_modern_sync_augmentation_datacentric](./chapters/ch04_modern_sync_augmentation_datacentric/README.md) | 동기 증강 엔진 및 데이터 중심 품질 클리닝 |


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

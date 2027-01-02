# Chapter 03. 히스토그램 · 노이즈 필터 · 이진화 (Histogram, Filter & Thresholding)

> 상위 허브: [chapters/README.md](../README.md) | 상세 교안: [docs/ch03_histogram_filter.md](../../docs/ch03_histogram_filter.md)

불균일 조명과 반사광, 노이즈가 섞인 제조 현장의 이미지를 안정적으로 정규화하기 위해 **포화 연산**, **256-bin 히스토그램**, **HE / CLAHE**, **4종 공간 필터(Mean/Gaussian/Median/Bilateral)**, **Otsu / Adaptive 이진화**를 학습합니다.

```mermaid
flowchart LR
    A["L1_intro (기초 분석)"] --> B["01_brightness_histogram.py"]
    A --> C["02_he_clahe.py"]
    A --> D["03_noise_filters.py"]
    A --> E["04_thresholding_otsu.py"]
    B --> F["L2_practice (실전 CLI)"]
    C --> F
    D --> F
    E --> F
    F --> G["lowlight_denoiser.py"]
    F --> H["threshold_benchmark.py"]
```

### 왜 배우는가 · 현업 적용 예시 · 이전 한계와 해결

| 기법/기능 | 사용 이유 & 업무 예시 | 이전 방식의 한계 → 해결점 | 부족한 점(주의/보완) |
| :--- | :--- | :--- | :--- |
| **포화 연산 & 히스토그램** | 저조도 라인 촬영본의 밝기 분포 진단 및 안전한 감마/선형 보정 | NumPy `+` 덧셈의 `uint8` 오버플로(흰→검 반전) → `cv2.add` 포화 연산·LUT 보정 | 과도한 감마 상승은 어두운 영역 센서 노이즈까지 함께 증폭 |
| **HE vs LAB L-채널 CLAHE** | 금속 표면 반사광과 그림자가 공존하는 부품 이미지의 국소 대비 개선 | 전역 HE는 밝은 영역을 하얗게 날림 → LAB `L` 채널에 타일 제한 CLAHE 적용 | `clipLimit`이 너무 크면 평탄한 배경에 거친 노이즈가 부각됨 |
| **공간 필터 4종** | 열 노이즈·먼지(점 잡음)·표면 거칠기를 유형별로 선택 제거 | Mean/Gaussian 블러는 스크래치 엣지까지 뭉갬 → 점 노이즈 `Median`, 엣지 보존 `Bilateral` | `Bilateral`은 연산량이 커서 실시간 고해상도 라인에선 속도 병목 주의 |
| **Otsu & Adaptive 이진화** | 조명 편차 환경에서 결함·계기판 문자 전경만 안정적으로 분리 | 고정 임계값은 조명 변동 시 즉시 실패 → Otsu 자동 탐색 및 지역 기반 Adaptive 적용 | `blockSize`(홀수)·`C` 파라미터를 현장 조명·결함 크기에 맞춰 튜닝해야 함 |

## 학습 구성

| 트랙 | 경로 | 주요 내용 |
| :--- | :--- | :--- |
| **L1 기초** | [L1_intro/README.md](./L1_intro/README.md) | 포화 연산, 히스토그램, HE vs CLAHE, 노이즈 필터 PSNR, Otsu/Adaptive |
| **L2 실전** | [L2_practice/README.md](./L2_practice/README.md) | 감마+Bilateral+LAB CLAHE 파이프라인, 이진화 속도·분리 벤치마크 |
| **이론 문서** | [docs/ch03_histogram_filter.md](../../docs/ch03_histogram_filter.md) | HE 과포화 한계, 필터별 주파수 특성, 이진화 알고리즘 선택 표 |

## 실행 방법

```bash
python chapters/ch03_histogram_filter/L1_intro/01_brightness_histogram.py
python chapters/ch03_histogram_filter/L1_intro/02_he_clahe.py
python chapters/ch03_histogram_filter/L1_intro/03_noise_filters.py
python chapters/ch03_histogram_filter/L1_intro/04_thresholding_otsu.py
python chapters/ch03_histogram_filter/L2_practice/lowlight_denoiser.py
python chapters/ch03_histogram_filter/L2_practice/threshold_benchmark.py
```

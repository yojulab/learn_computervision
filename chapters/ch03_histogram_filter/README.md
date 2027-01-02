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

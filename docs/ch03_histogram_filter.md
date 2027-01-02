# Chapter 03 이론 가이드: 히스토그램 · 노이즈 필터 · 이진화

## 기술 사용 이유 · 실무 업무 예시 · 한계와 보완

| 항목 | 핵심 내용 |
| :--- | :--- |
| **사용 이유 & 분야·업무 예시** | **저조도 생산 라인 품질 보정·금속 반사광 환경 전경 분리**에서 어두운 부품의 미세 결함을 색 왜곡 없이 선명화하기 위해 사용합니다. |
| **이전 미해결 한계 → 해결점** | 단순 덧셈(`uint8` 오버플로)·전역 HE 과포화·일반 블러의 엣지 손실·고정 임계값 실패 → 포화 연산, LAB L-채널 CLAHE, Median/Bilateral 필터, Otsu/Adaptive 이진화로 해결합니다. |
| **부족한 점(한계) & 다음 연결** | `Bilateral` 연산 비용과 `blockSize` 튜닝 부담이 있으며, 끊어진 외곽 연결·결함 좌표화·비디오 처리는 미해결입니다 → **Ch.04 엣지·컨투어·비디오**로 이어집니다. |

## 1. 전처리 개선 파이프라인

불균일 조명과 반사광이 혼재된 현장 이미지에서는 **밝기 보정(Gamma) → 에지 보존 노이즈 제거(Bilateral) → 국소 대비 개선(LAB CLAHE) → 적응형 이진화** 순서로 처리해야 결함 신호가 소실되지 않습니다.

```mermaid
flowchart LR
    I["저조도 입력"] --> G["Gamma LUT 보정"]
    G --> B["Bilateral 노이즈 제거"]
    B --> C["LAB L-채널 CLAHE"]
    C --> T["Otsu / Adaptive 이진화"]
```

## 2. 공간 필터 비교표

| 필터 | OpenCV 함수 | 에지 보존 | 최적 노이즈 유형 | 비고 |
| :--- | :--- | :--- | :--- | :--- |
| **Mean(평균)** | `cv2.blur` | 낮음 | 약한 랜덤 노이즈 | 연산 매우 빠름 |
| **Gaussian** | `cv2.GaussianBlur` | 보통 | 가우시안(열) 노이즈 | 이진화 전 전처리 표준 |
| **Median(중앙값)** | `cv2.medianBlur` | 우수 | **Salt & Pepper(점) 노이즈** | 비선형 필터 |
| **Bilateral** | `cv2.bilateralFilter` | **매우 우수** | 저조도 표면 노이즈 | 연산 비용 상대적으로 높음 |

## 3. 전역 vs 적응형 이진화 선택 기준

| 기법 | 특징 | 권장 조건 |
| :--- | :--- | :--- |
| **Fixed Threshold** | 단일 고정 임계값 `T` | 조명이 완벽히 통제된 환경 |
| **Otsu** | 클래스 간 분산 최대화 자동 `T` | 히스토그램이 뚜렷한 쌍봉(Bimodal) 분포 |
| **Triangle** | 히스토그램 피크~꼬리 거리 기반 | 배경이 지배적인 단봉(Unimodal) 분포 |
| **Adaptive Mean/Gauss** | 국소 윈도우별 동적 임계값 | **불균일 조명·그림자·반사광** 존재 시 |

## 4. 실습 연결

- [chapters/ch03_histogram_filter/README.md](../chapters/ch03_histogram_filter/README.md)
- [L1_intro/01_brightness_histogram.py](../chapters/ch03_histogram_filter/L1_intro/01_brightness_histogram.py)
- [L1_intro/02_he_clahe.py](../chapters/ch03_histogram_filter/L1_intro/02_he_clahe.py)
- [L1_intro/03_noise_filters.py](../chapters/ch03_histogram_filter/L1_intro/03_noise_filters.py)
- [L1_intro/04_thresholding_otsu.py](../chapters/ch03_histogram_filter/L1_intro/04_thresholding_otsu.py)
- [L2_practice/lowlight_denoiser.py](../chapters/ch03_histogram_filter/L2_practice/lowlight_denoiser.py)
- [L2_practice/threshold_benchmark.py](../chapters/ch03_histogram_filter/L2_practice/threshold_benchmark.py)

# Ch03 L1_intro. 히스토그램 · 필터 · 이진화 기초

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch03_histogram_filter.md](../../../docs/ch03_histogram_filter.md)

저조도 및 반사광 환경에서 이미지의 밝기 분포를 진단하고, 대비 개선·노이즈 제거·전경 분리를 단계별로 실험합니다.

```mermaid
flowchart LR
    S["part_lowlight.png"] --> H1["01_brightness_histogram.py"]
    S --> H2["02_he_clahe.py"]
    S --> H3["03_noise_filters.py"]
    S --> H4["04_thresholding_otsu.py"]
    H1 --> O["output/ch03_histogram_filter/"]
    H2 --> O
    H3 --> O
    H4 --> O
```

| 파일 | 핵심 API | 비교 지표 |
| :--- | :--- | :--- |
| [01_brightness_histogram.py](./01_brightness_histogram.py) | `cv2.add`, `cv2.convertScaleAbs`, `cv2.calcHist` | 오버플로우 vs 포화 연산 평균 휘도 |
| [02_he_clahe.py](./02_he_clahe.py) | `cv2.equalizeHist`, `cv2.createCLAHE` | Grayscale 및 LAB L 채널 표준편차 |
| [03_noise_filters.py](./03_noise_filters.py) | `blur`, `GaussianBlur`, `medianBlur`, `bilateralFilter` | Salt & Pepper 노이즈 PSNR(dB) |
| [04_thresholding_otsu.py](./04_thresholding_otsu.py) | `cv2.threshold`, `cv2.adaptiveThreshold` | Otsu 임계값 및 전경 픽셀 비율 |
```

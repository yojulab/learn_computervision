# Ch03 L1_intro. 히스토그램 · 필터 · 이진화 기초

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch03_histogram_filter.md](../../../docs/ch03_histogram_filter.md)

저조도 및 반사광 환경에서 이미지의 밝기 분포를 진단하고, 대비 개선·노이즈 제거·전경 분리를 단계별로 실험합니다.

> **이 단계가 필요한 이유**: 기하·색공간을 맞춰도 저조도·반사광·점 노이즈가 섞이면 결함 신호가 묻힙니다. 개별 기법의 파라미터 영향을 비교 그리드로 먼저 파악합니다. (한계: 다단계 조합 파이프라인과 속도 벤치마크는 `L2_practice`로 확장합니다.)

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

| 파일 | 핵심 API | 사용 이유 · 비교 지표 · 한계/보완 |
| :--- | :--- | :--- |
| [01_brightness_histogram.py](./01_brightness_histogram.py) | `cv2.add`, `cv2.convertScaleAbs`, `cv2.calcHist` | `uint8` 오버플로 방지 및 밝기 분포 진단 (단순 밝기 상향은 노이즈까지 증폭) |
| [02_he_clahe.py](./02_he_clahe.py) | `cv2.equalizeHist`, `cv2.createCLAHE` | 전역 HE 과포화 극복 및 LAB L채널 국소 대비 향상 (`clipLimit` 과도 시 질감 거칠어짐) |
| [03_noise_filters.py](./03_noise_filters.py) | `blur`, `GaussianBlur`, `medianBlur`, `bilateralFilter` | 노이즈 유형별 PSNR(dB) 비교 (점 잡음은 `Median`, 엣지 보존은 `Bilateral`, 단 연산 느림) |
| [04_thresholding_otsu.py](./04_thresholding_otsu.py) | `cv2.threshold`, `cv2.adaptiveThreshold` | 불균일 조명 전경 분리 (고정 임계값 실패 → Otsu/Adaptive, `blockSize` 홀수 필수) |

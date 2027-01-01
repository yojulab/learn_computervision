# Chapter 01 이론 가이드: 이미지 입출력과 색 공간

## 1. 이미지 배열 구조와 채널 순서

OpenCV는 이미지를 NumPy `ndarray`로 다루며 기본 축 순서는 **`(Height, Width, Channels)`**, 자료형은 **`uint8` (0~255)**, 기본 채널 순서는 **BGR**입니다. Matplotlib·PIL·PyTorch 모델 입력은 **RGB**를 기대하므로 시각화나 추론 직전에 반드시 채널을 변환해야 합니다.

```mermaid
flowchart LR
    Disk["PNG / JPEG 파일"] --> CV["cv2.imread (BGR uint8)"]
    CV --> Gray["BT.601 Grayscale (H, W)"]
    CV --> HSV["HSV (H:0-179, S/V:0-255)"]
    CV --> LAB["CIE-LAB (L:명도, A/B:색도)"]
    CV --> RGB["bgr_to_rgb (Matplotlib/PyTorch)"]
```

## 2. 색 공간 비교 요약

| 색 공간 | OpenCV 상수 | 8-bit 채널 범위 | 장점 | 주요 실무 활용 |
| :--- | :--- | :--- | :--- | :--- |
| **BGR / RGB** | `COLOR_BGR2RGB` | 각 `0 ~ 255` | 디스플레이·모델 표준 | 파일 I/O, CNN/ViT 입력 텐서 |
| **Grayscale** | `COLOR_BGR2GRAY` | `0 ~ 255` | 연산량 1/3 감소 | 에지 검출, 이진화, OCR |
| **HSV** | `COLOR_BGR2HSV` | `H: 0~179`, `S/V: 0~255` | 조명(V)과 색상(H) 분리 | 특정 색상 마스킹, 결함 마커 검출 |
| **CIE-LAB** | `COLOR_BGR2LAB` | `L/A/B: 0~255` (`128`=중립) | 지각적 균일성 우수 | L 채널 CLAHE, 색차(ΔE) 검사 |

## 3. 빨강(Red) HSV 마스킹 주의사항

OpenCV 8-bit HSV에서 **Hue는 0~179**로 2° 단위로 압축됩니다. 빨강은 `0°`와 `360°` 경계에 걸쳐 있으므로 단일 구간이 아니라 **`[0, 12]`와 `[165, 179]` 두 구간을 `cv2.bitwise_or`로 결합**해야 누락 없이 검출할 수 있습니다.

## 4. 실습 연결

- [chapters/ch01_image_color/README.md](../chapters/ch01_image_color/README.md)
- [L1_intro/01_read_write_shape.py](../chapters/ch01_image_color/L1_intro/01_read_write_shape.py)
- [L1_intro/02_rgb_bgr_gray.py](../chapters/ch01_image_color/L1_intro/02_rgb_bgr_gray.py)
- [L1_intro/03_hsv_lab_conversion.py](../chapters/ch01_image_color/L1_intro/03_hsv_lab_conversion.py)
- [L2_practice/hsv_color_masking_cli.py](../chapters/ch01_image_color/L2_practice/hsv_color_masking_cli.py)
- [L2_practice/batch_color_converter.py](../chapters/ch01_image_color/L2_practice/batch_color_converter.py)

# Chapter 01. 이미지 입출력 & 색 공간 (Image I/O & Color Space)

> 상위 허브: [chapters/README.md](../README.md) | 상세 교안: [docs/ch01_image_color.md](../../docs/ch01_image_color.md)

이 챕터는 OpenCV와 NumPy로 이미지를 읽고 저장하는 기초부터 **BGR/RGB 채널 순서**, **Grayscale(BT.601) 변환**, **HSV · CIE-LAB 색 공간 분해**, 그리고 제조 부품의 색상 영역을 안정적으로 분리하는 **HSV 색상 마스킹 CLI** 및 **배치 색 공간 변환기**까지 다룹니다.

```mermaid
flowchart LR
    A["L1_intro (기초 개념)"] --> B["01_read_write_shape.py"]
    A --> C["02_rgb_bgr_gray.py"]
    A --> D["03_hsv_lab_conversion.py"]
    B --> E["L2_practice (실전 CLI)"]
    C --> E
    D --> E
    E --> F["hsv_color_masking_cli.py"]
    E --> G["batch_color_converter.py"]
```

## 학습 구성

| 트랙 | 경로 | 주요 내용 |
| :--- | :--- | :--- |
| **L1 기초** | [L1_intro/README.md](./L1_intro/README.md) | `shape`/`dtype`, JPEG 압축 PSNR, BGR↔RGB, HSV/LAB 채널 해석 |
| **L2 실전** | [L2_practice/README.md](./L2_practice/README.md) | 다중 색상 HSV 마스킹 CLI, 배치 색 공간 일괄 변환기 |
| **이론 문서** | [docs/ch01_image_color.md](../../docs/ch01_image_color.md) | 채널 순서, 색 공간별 범위·용도, 헤드리스 시각화 설계 가이드 |

## 실행 방법

```bash
python chapters/ch01_image_color/L1_intro/01_read_write_shape.py
python chapters/ch01_image_color/L1_intro/02_rgb_bgr_gray.py
python chapters/ch01_image_color/L1_intro/03_hsv_lab_conversion.py
python chapters/ch01_image_color/L2_practice/hsv_color_masking_cli.py --color all
python chapters/ch01_image_color/L2_practice/batch_color_converter.py --spaces hsv lab gray
```

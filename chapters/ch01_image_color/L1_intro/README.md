# Ch01 L1_intro. 이미지 I/O와 색 공간 기초

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch01_image_color.md](../../../docs/ch01_image_color.md)

이 폴더의 스크립트는 `# %%` 셀 구분자로 작성되어 있으며, 단독 실행 시 `ensure_samples()`를 호출해 합성 데이터를 자동 준비하고 비교 그리드를 `output/ch01_image_color/` 아래에 저장합니다.

```mermaid
flowchart LR
    S["part_lowlight.png"] --> P1["01_read_write_shape.py (I/O, PSNR)"]
    S --> P2["02_rgb_bgr_gray.py (BGR-RGB, BT.601)"]
    S --> P3["03_hsv_lab_conversion.py (HSV, LAB)"]
    P1 --> O["output/ch01_image_color/"]
    P2 --> O
    P3 --> O
```

| 파일 | 핵심 API | 검증 출력물 |
| :--- | :--- | :--- |
| [01_read_write_shape.py](./01_read_write_shape.py) | `cv2.imread`, `cv2.imwrite`, `cv2.absdiff` | PNG vs JPEG(Q=50) 크기·PSNR 비교 그리드 |
| [02_rgb_bgr_gray.py](./02_rgb_bgr_gray.py) | `cv2.cvtColor`, `cv2.split`, BT.601 수식 | BGR 오표시 vs RGB 정상 표시 및 개별 채널 |
| [03_hsv_lab_conversion.py](./03_hsv_lab_conversion.py) | `COLOR_BGR2HSV`, `COLOR_BGR2LAB` | H/S/V 및 L/A/B 채널 통계와 시각화 그리드 |

# Ch01 L1_intro. 이미지 I/O와 색 공간 기초

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch01_image_color.md](../../../docs/ch01_image_color.md)

이 폴더의 스크립트는 `# %%` 셀 구분자로 작성되어 있으며, 단독 실행 시 `ensure_samples()`를 호출해 합성 데이터를 자동 준비하고 비교 그리드를 `output/ch01_image_color/` 아래에 저장합니다.

> **이 단계가 필요한 이유**: 실무 마스킹·배치 파이프라인(`L2_practice`)에 들어가기 전에 배열 축(`HWC`)·자료형(`uint8`)·색공간 채널 범위 차이를 단일 기능 단위로 분리해 확인합니다. (한계: 단일 샘플 중심이라 CLI 자동화·폴더 일괄 처리가 필요해집니다.)

```mermaid
flowchart LR
    S["part_lowlight.png"] --> P1["01_read_write_shape.py (I/O, PSNR)"]
    S --> P2["02_rgb_bgr_gray.py (BGR-RGB, BT.601)"]
    S --> P3["03_hsv_lab_conversion.py (HSV, LAB)"]
    P1 --> O["output/ch01_image_color/"]
    P2 --> O
    P3 --> O
```

| 파일 | 핵심 API | 사용 이유 · 검증 출력물 · 한계/보완 |
| :--- | :--- | :--- |
| [01_read_write_shape.py](./01_read_write_shape.py) | `cv2.imread`, `cv2.imwrite`, `cv2.absdiff` | 제조 원본 무결성 확인. PNG vs JPEG(Q=50) 크기·PSNR 비교 (JPEG 손실 한계 → 학습 원본은 PNG 보존) |
| [02_rgb_bgr_gray.py](./02_rgb_bgr_gray.py) | `cv2.cvtColor`, `cv2.split`, BT.601 수식 | 시각화·모델 입력 색 반전 방지 및 연산 축소. BGR 오표시 vs RGB 정상 표시 (Gray는 색상 소실 주의) |
| [03_hsv_lab_conversion.py](./03_hsv_lab_conversion.py) | `COLOR_BGR2HSV`, `COLOR_BGR2LAB` | 조명·색상 분리를 통한 마스킹/대비 보정 준비. H/S/V·L/A/B 채널 통계 (OpenCV `H: 0~179` 범위 주의) |

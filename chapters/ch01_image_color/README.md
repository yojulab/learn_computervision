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

### 왜 배우는가 · 현업 적용 예시 · 이전 한계와 해결

| 기법/기능 | 사용 이유 & 업무 예시 | 이전 방식의 한계 → 해결점 | 부족한 점(주의/보완) |
| :--- | :--- | :--- | :--- |
| **`(H,W,C)` · `uint8` / PSNR** | 제조 외관 검사 원본 무결성 확인 및 저장 포맷(PNG vs JPEG) 손실 점검 | 화질 저하를 눈으로만 판단 → `absdiff`·PSNR 수치로 미세 결함 손실 검증 | JPEG 반복 저장 시 고주파 결함이 영구 손실되므로 원본은 PNG 권장 |
| **BGR↔RGB · BT.601 Grayscale** | Matplotlib/PyTorch 입력 색 반전 방지, OCR·엣지 전처리 연산량 1/3 축소 | OpenCV BGR 그대로 표시해 색상 오판 → 채널 변환 및 가중 휘도 변환 정립 | Grayscale은 색상 정보가 사라지므로 컬러 마커 구별에는 부적합 |
| **HSV 색공간 & 마스킹** | 조명 편차가 있는 컨베이어에서 빨강/초록/파랑/노랑 부품·마커 분리 | BGR은 밝기·색이 섞여 그림자에 취약 → H 채널 분리 및 빨강 양끝(`[0,12]`·`[165,179]`) OR 결합 | 흰색·검정·저채도 반사광이 섞일 수 있어 S/V 하한선과 모폴로지 보완 필요 |
| **CIE-LAB & 배치 변환기** | 다량 부품 이미지의 조명 독립 명도 보정(`Ch.03` CLAHE) 사전 준비 | 수동 단건 변환은 배치 재현 불가 → `batch_color_converter.py` CLI 일괄 변환 | 극단적 색온도 변화·금속 난반사는 화이트밸런스/편광 필터로 별도 보완 |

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

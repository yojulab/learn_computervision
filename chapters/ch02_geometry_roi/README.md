# Chapter 02. 기하 변환 & ROI 추출 (Geometry & ROI)

> 상위 허브: [chapters/README.md](../README.md) | 상세 교안: [docs/ch02_geometry_roi.md](../../docs/ch02_geometry_roi.md)

이 챕터는 이미지 크기 조절 시 **보간법(INTER_NEAREST / INTER_LINEAR / INTER_CUBIC)** 차이, 2×3 **어파인 변환(이동·회전·전단)**, 3×3 **원근 변환(Homography)** 을 다루고, 기울어진 계기판 정면 보정기와 **Letterbox 패딩** 기반 ROI 배치 크로퍼를 구현합니다.

```mermaid
flowchart LR
    A["L1_intro (기초 변환)"] --> B["01_resize_crop_flip.py"]
    A --> C["02_affine_transform.py"]
    A --> D["03_perspective_homography.py"]
    B --> E["L2_practice (실전 CLI)"]
    C --> E
    D --> E
    E --> F["gauge_perspective_rectifier.py"]
    E --> G["roi_batch_cropper.py"]
```

## 학습 구성

| 트랙 | 경로 | 주요 내용 |
| :--- | :--- | :--- |
| **L1 기초** | [L1_intro/README.md](./L1_intro/README.md) | 보간법 비교, 크롭/반전, 어파인 행렬, 4점 호모그래피 |
| **L2 실전** | [L2_practice/README.md](./L2_practice/README.md) | 꼭짓점 자동 정렬 원근 보정기, Letterbox ROI 일괄 크로퍼 |
| **이론 문서** | [docs/ch02_geometry_roi.md](../../docs/ch02_geometry_roi.md) | 변환 행렬 자유도, 보간법 선택 기준, Letterbox 좌표 보존 |

## 실행 방법

```bash
python chapters/ch02_geometry_roi/L1_intro/01_resize_crop_flip.py
python chapters/ch02_geometry_roi/L1_intro/02_affine_transform.py
python chapters/ch02_geometry_roi/L1_intro/03_perspective_homography.py
python chapters/ch02_geometry_roi/L2_practice/gauge_perspective_rectifier.py
python chapters/ch02_geometry_roi/L2_practice/roi_batch_cropper.py --size 224
```

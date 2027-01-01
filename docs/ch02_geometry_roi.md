# Chapter 02 이론 가이드: 기하 변환과 ROI 추출

## 1. 기하 변환 계층과 행렬 자유도

기하 변환은 픽셀의 위치 좌표를 새로운 좌표로 매핑하는 연산입니다. 자유도가 높을수록 더 복잡한 왜곡을 보정할 수 있지만 필요한 대응점 수도 늘어납니다.

```mermaid
flowchart LR
    T1["리사이즈 / 크롭 / 반전"] --> T2["어파인 변환 (2x3, 3점 대응)"]
    T2 --> T3["원근 호모그래피 (3x3, 4점 대응)"]
    T3 --> T4["Letterbox ROI 정규화"]
```

| 변환 유형 | 행렬 크기 | 자유도(DoF) | 최소 대응점 | 보존 성질 | 대표 API |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **강체/회전** | `2 × 3` | 3 (이동+회전) | 2점 | 길이, 각도, 평행성 | `cv2.getRotationMatrix2D` |
| **어파인(Affine)** | `2 × 3` | 6 | 3점 | 직선성, 평행성 | `cv2.getAffineTransform`, `warpAffine` |
| **원근(Homography)** | `3 × 3` | 8 | 4점 | 직선성 (평행성 미보존) | `cv2.getPerspectiveTransform`, `warpPerspective` |

## 2. 리사이즈 보간법 선택 가이드

| 보간법 | 특징 | 권장 상황 |
| :--- | :--- | :--- |
| `cv2.INTER_NEAREST` | 가장 빠름, 계단 현상 발생 | 세그멘테이션 마스크·라벨 맵 리사이즈 |
| `cv2.INTER_AREA` | 픽셀 영역 평균 기반 | **이미지 축소(Downsampling)** 시 모아레 최소화 |
| `cv2.INTER_LINEAR` | 속도와 품질의 균형 | 실시간 추론 및 일반 확대 |
| `cv2.INTER_CUBIC` | 4×4 주변 픽셀 사용, 선명 | 정밀 확대 및 계기판 원근 보정 |

## 3. Letterbox 패딩이 필요한 이유

객체 탐지/분류 모델의 정사각형 입력(`224×224`, `640×640`)에 맞게 이미지를 강제 스트레치하면 종횡비가 왜곡됩니다. **Letterbox 리사이즈**는 짧은 변을 기준으로 여백(예: 회색 `114, 114, 114`)을 채워 원래 비율을 유지합니다.

## 4. 실습 연결

- [chapters/ch02_geometry_roi/README.md](../chapters/ch02_geometry_roi/README.md)
- [L1_intro/01_resize_crop_flip.py](../chapters/ch02_geometry_roi/L1_intro/01_resize_crop_flip.py)
- [L1_intro/02_affine_transform.py](../chapters/ch02_geometry_roi/L1_intro/02_affine_transform.py)
- [L1_intro/03_perspective_homography.py](../chapters/ch02_geometry_roi/L1_intro/03_perspective_homography.py)
- [L2_practice/gauge_perspective_rectifier.py](../chapters/ch02_geometry_roi/L2_practice/gauge_perspective_rectifier.py)
- [L2_practice/roi_batch_cropper.py](../chapters/ch02_geometry_roi/L2_practice/roi_batch_cropper.py)

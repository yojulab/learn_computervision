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

### 왜 배우는가 · 현업 적용 예시 · 이전 한계와 해결

| 기법/기능 | 사용 이유 & 업무 예시 | 이전 방식의 한계 → 해결점 | 부족한 점(주의/보완) |
| :--- | :--- | :--- | :--- |
| **Resize 보간법 선택** | 고해상도 산업 카메라 영상을 추론·검사 크기로 축소/확대할 때 화질·라벨 보호 | 기본 보간 일괄 적용 시 모아레·마스크 ID 깨짐 → 축소 `INTER_AREA`, 확대 `CUBIC`, 마스크 `NEAREST` | 단순 리사이즈는 종횡비 왜곡을 유발할 수 있음 |
| **Letterbox 패딩** | 분류/탐지 모델(`224×224`, `640×640`) 입력 시 부품 비율 찌그러짐 방지 | 강제 스트레치로 원형 부품이 타원화 → 비율 유지 + 회색 여백 패딩 | 여백 비율이 지나치면 유효 픽셀 낭비·추론 비용 증가 가능 |
| **Affine (3점, 2×3)** | PCB/부품의 평면 회전·이동·전단 정렬 및 데이터 증강 기초 | 단순 회전만으로는 전단·스케일 대응 불가 → 3점 대응 행렬로 평행성 유지 변환 | 카메라 기울기로 생긴 원근 사다리꼴 왜곡은 보정 불가 |
| **Homography (4점, 3×3)** | 기울어진 설비 계기판·물류 송장·바코드 라벨을 정면 사각형으로 보정 | Affine의 평행선 제약 한계 → 4점 꼭짓점(`TL→TR→BR→BL`) 원근 변환으로 정면 복원 | 꼭짓점 순서가 꼬이거나 곡면/심한 3D 왜곡 시 결과가 무너져 캘리브레이션 필요 |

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

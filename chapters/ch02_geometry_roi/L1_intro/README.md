# Ch02 L1_intro. 기하 변환 기초

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch02_geometry_roi.md](../../../docs/ch02_geometry_roi.md)

리사이즈 보간법부터 2×3 어파인 행렬, 3×3 원근 호모그래피까지 좌표 매핑의 핵심 원리를 시각적 비교 그리드로 확인합니다.

> **이 단계가 필요한 이유**: `Ch.01`에서 색상을 분리해도 크기·기울기·원근 왜곡이 남아 있으면 모델·OCR 입력이 찌그러집니다. 보간법과 행렬 자유도 차이를 단일 스크립트로 검증합니다. (한계: JSON 기반 자동 정렬·배치 크롭은 `L2_practice`에서 해결합니다.)

```mermaid
flowchart LR
    S1["part_lowlight.png"] --> R["01_resize_crop_flip.py"]
    S1 --> A["02_affine_transform.py"]
    S2["tilted_gauge.png + gauge_corners.json"] --> P["03_perspective_homography.py"]
    R --> O["output/ch02_geometry_roi/"]
    A --> O
    P --> O
```

| 파일 | 핵심 API | 사용 이유 · 비교 항목 · 한계/보완 |
| :--- | :--- | :--- |
| [01_resize_crop_flip.py](./01_resize_crop_flip.py) | `cv2.resize`, `cv2.flip` | 축소/확대 화질 저하 방지 (`INTER_NEAREST`/`LINEAR`/`CUBIC`). 강제 리사이즈 비율 왜곡 → Letterbox로 보완 |
| [02_affine_transform.py](./02_affine_transform.py) | `cv2.getRotationMatrix2D`, `cv2.getAffineTransform` | 평면 이동·회전+스케일·3점 전단. 평행성 유지 한계로 원근 사다리꼴 왜곡 보정 불가 |
| [03_perspective_homography.py](./03_perspective_homography.py) | `cv2.getPerspectiveTransform`, `cv2.warpPerspective` | 기울어진 계기판 4점 정면 보정. 꼭짓점 순서 오입력 시 왜곡 발생 → 자동 정렬로 보완 |

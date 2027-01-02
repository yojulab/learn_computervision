# Ch02 L1_intro. 기하 변환 기초

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch02_geometry_roi.md](../../../docs/ch02_geometry_roi.md)

리사이즈 보간법부터 2×3 어파인 행렬, 3×3 원근 호모그래피까지 좌표 매핑의 핵심 원리를 시각적 비교 그리드로 확인합니다.

```mermaid
flowchart LR
    S1["part_lowlight.png"] --> R["01_resize_crop_flip.py"]
    S1 --> A["02_affine_transform.py"]
    S2["tilted_gauge.png + gauge_corners.json"] --> P["03_perspective_homography.py"]
    R --> O["output/ch02_geometry_roi/"]
    A --> O
    P --> O
```

| 파일 | 핵심 API | 비교 항목 |
| :--- | :--- | :--- |
| [01_resize_crop_flip.py](./01_resize_crop_flip.py) | `cv2.resize`, `cv2.flip` | `INTER_NEAREST`, `INTER_LINEAR`, `INTER_CUBIC` |
| [02_affine_transform.py](./02_affine_transform.py) | `cv2.getRotationMatrix2D`, `cv2.getAffineTransform` | 이동, 회전+스케일, 3점 전단 변환 |
| [03_perspective_homography.py](./03_perspective_homography.py) | `cv2.getPerspectiveTransform`, `cv2.warpPerspective` | 기울어진 계기판 4점 정면 보정 |

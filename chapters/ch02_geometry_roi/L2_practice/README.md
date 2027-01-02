# Ch02 L2_practice. 계기판 원근 보정 & ROI Letterbox 크로퍼

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch02_geometry_roi.md](../../../docs/ch02_geometry_roi.md)

실무에서 자주 등장하는 JSON 메타데이터 기반 계기판 정면 보정과 딥러닝 입력 규격에 맞춘 **종횡비 유지 Letterbox 패딩** 크롭을 CLI로 자동화합니다.

```mermaid
flowchart TD
    J1["gauge_corners.json"] --> G["gauge_perspective_rectifier.py"]
    G --> G1["TL, TR, BR, BL 자동 정렬 + warpPerspective"]
    J2["roi_targets.json"] --> C["roi_batch_cropper.py"]
    C --> C1["xyxy 클리핑 + Letterbox 패딩 (224x224)"]
```

| 스크립트 | 기본 입력 | 주요 CLI 옵션 | 출력 경로 |
| :--- | :--- | :--- | :--- |
| [gauge_perspective_rectifier.py](./gauge_perspective_rectifier.py) | `gauge_corners.json` | `--corners-json`, `--width`, `--height`, `--out-dir` | `output/ch02_geometry_roi/gauge_rectifier/` |
| [roi_batch_cropper.py](./roi_batch_cropper.py) | `roi_targets.json` | `--targets-json`, `--size`, `--out-dir` | `output/ch02_geometry_roi/roi_crops/` |

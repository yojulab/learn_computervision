# Ch02 L2_practice. 계기판 원근 보정 & ROI Letterbox 크로퍼

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch02_geometry_roi.md](../../../docs/ch02_geometry_roi.md)

실무에서 자주 등장하는 JSON 메타데이터 기반 계기판 정면 보정과 딥러닝 입력 규격에 맞춘 **종횡비 유지 Letterbox 패딩** 크롭을 CLI로 자동화합니다.

> **L1 대비 이 단계가 필요한 이유**: 수동 좌표 입력·단건 변환으로는 다수 설비 계기판과 ROI 목록을 일관되게 정규화할 수 없습니다. 꼭짓점 자동 정렬과 경계 클리핑을 결합해 자동화합니다. (한계: 저조도·반사광 노이즈는 `Ch.03`에서 해결합니다.)

```mermaid
flowchart TD
    J1["gauge_corners.json"] --> G["gauge_perspective_rectifier.py"]
    G --> G1["TL, TR, BR, BL 자동 정렬 + warpPerspective"]
    J2["roi_targets.json"] --> C["roi_batch_cropper.py"]
    C --> C1["xyxy 클리핑 + Letterbox 패딩 (224x224)"]
```

| 스크립트 | 기본 입력 | 주요 CLI 옵션 | 사용 이유 · 한계/보완 |
| :--- | :--- | :--- | :--- |
| [gauge_perspective_rectifier.py](./gauge_perspective_rectifier.py) | `gauge_corners.json` | `--corners-json`, `--width`, `--height`, `--out-dir` | 꼭짓점 순서 혼선 방지 및 계기판·송장 정면 보정 (렌즈 곡면 왜곡은 카메라 캘리브레이션 필요) |
| [roi_batch_cropper.py](./roi_batch_cropper.py) | `roi_targets.json` | `--targets-json`, `--size`, `--out-dir` | 비율 찌그러짐 없는 `224×224` Letterbox ROI 일괄 추출 (과도한 패딩 비율 시 정보 밀도 저하 주의) |

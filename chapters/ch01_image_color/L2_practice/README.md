# Ch01 L2_practice. HSV 마스킹 & 배치 색 공간 변환 CLI

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch01_image_color.md](../../../docs/ch01_image_color.md)

기초 개념을 실무형 명령줄 도구(`argparse`)로 확장합니다. 모든 스크립트는 인자 없이 실행해도 기본 샘플 데이터(`data/samples/`)를 사용해 정상 종료됩니다.

> **L1 대비 이 단계가 필요한 이유**: `L1_intro`의 단건 색공간 변환만으로는 실제 라인의 다중 색상 부품 분리와 수백 장 배치 변환을 반복할 수 없습니다. CLI 파라미터화와 모폴로지 후처리를 결합합니다. (한계: 기울어진 부품·원근 왜곡 보정은 `Ch.02`로 이어집니다.)

```mermaid
flowchart TD
    I1["part_lowlight.png"] --> M["hsv_color_masking_cli.py"]
    M --> M1["inRange + Morphology (Open/Close)"]
    M1 --> O1["색상별 마스크 & 요약 그리드"]
    I2["batch_parts/*.png"] --> B["batch_color_converter.py"]
    B --> O2["hsv/, lab/, gray/ 일괄 저장"]
```

| 스크립트 | 기본 입력 | 주요 CLI 옵션 | 사용 이유 · 한계/보완 |
| :--- | :--- | :--- | :--- |
| [hsv_color_masking_cli.py](./hsv_color_masking_cli.py) | `part_lowlight.png` | `--input`, `--color`, `--kernel`, `--out-dir` | 빨강 양끝 구간 통합 + Open/Close로 조명 변화 부품 분리 (극단적 난반사는 편광·S/V 튜닝 필요) |
| [batch_color_converter.py](./batch_color_converter.py) | `batch_parts/` | `--input-dir`, `--spaces`, `--out-dir` | 전처리 폴더 전체를 HSV/LAB/GRAY로 일괄 변환해 재현성 확보 (대용량 시 병렬 처리 보완 권장) |

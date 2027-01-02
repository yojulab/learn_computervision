# Ch01 L2_practice. HSV 마스킹 & 배치 색 공간 변환 CLI

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch01_image_color.md](../../../docs/ch01_image_color.md)

기초 개념을 실무형 명령줄 도구(`argparse`)로 확장합니다. 모든 스크립트는 인자 없이 실행해도 기본 샘플 데이터(`data/samples/`)를 사용해 정상 종료됩니다.

```mermaid
flowchart TD
    I1["part_lowlight.png"] --> M["hsv_color_masking_cli.py"]
    M --> M1["inRange + Morphology (Open/Close)"]
    M1 --> O1["색상별 마스크 & 요약 그리드"]
    I2["batch_parts/*.png"] --> B["batch_color_converter.py"]
    B --> O2["hsv/, lab/, gray/ 일괄 저장"]
```

| 스크립트 | 기본 입력 | 주요 CLI 옵션 | 출력 경로 |
| :--- | :--- | :--- | :--- |
| [hsv_color_masking_cli.py](./hsv_color_masking_cli.py) | `part_lowlight.png` | `--input`, `--color`, `--kernel`, `--out-dir` | `output/ch01_image_color/hsv_masking/` |
| [batch_color_converter.py](./batch_color_converter.py) | `batch_parts/` | `--input-dir`, `--spaces`, `--out-dir` | `output/ch01_image_color/batch_converted/` |

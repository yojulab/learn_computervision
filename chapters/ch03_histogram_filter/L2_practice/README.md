# Ch03 L2_practice. 저조도 개선 파이프라인 & 이진화 벤치마크

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch03_histogram_filter.md](../../../docs/ch03_histogram_filter.md)

실무 검사 라인에서 바로 활용할 수 있는 **감마 + Bilateral + LAB CLAHE** 개선 파이프라인과 **5종 이진화 속도/성능 벤치마크** CLI를 제공합니다.

```mermaid
flowchart TD
    I["part_lowlight.png"] --> D["lowlight_denoiser.py"]
    D --> D1["Gamma LUT -> Bilateral -> LAB CLAHE"]
    I --> T["threshold_benchmark.py"]
    T --> T1["Fixed / Otsu / Triangle / Adaptive Mean & Gauss"]
```

| 스크립트 | 기본 입력 | 주요 CLI 옵션 | 출력 경로 |
| :--- | :--- | :--- | :--- |
| [lowlight_denoiser.py](./lowlight_denoiser.py) | `part_lowlight.png` | `--input`, `--gamma`, `--clip`, `--out-dir` | `output/ch03_histogram_filter/lowlight_denoiser/` |
| [threshold_benchmark.py](./threshold_benchmark.py) | `part_lowlight.png` | `--input`, `--repeats`, `--out-dir` | `output/ch03_histogram_filter/threshold_benchmark/` |

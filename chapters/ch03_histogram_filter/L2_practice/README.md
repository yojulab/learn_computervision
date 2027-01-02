# Ch03 L2_practice. 저조도 개선 파이프라인 & 이진화 벤치마크

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch03_histogram_filter.md](../../../docs/ch03_histogram_filter.md)

실무 검사 라인에서 바로 활용할 수 있는 **감마 + Bilateral + LAB CLAHE** 개선 파이프라인과 **5종 이진화 속도/성능 벤치마크** CLI를 제공합니다.

> **L1 대비 이 단계가 필요한 이유**: 단일 필터·단일 평활화만으로는 어두운 부품의 결함 엣지를 유지하면서 반사광을 억제하기 어렵습니다. 단계별 순서 조합과 처리 시간 계측을 통합합니다. (한계: 끊어진 결함 연결·좌표화·비디오 처리는 `Ch.04`로 이어집니다.)

```mermaid
flowchart TD
    I["part_lowlight.png"] --> D["lowlight_denoiser.py"]
    D --> D1["Gamma LUT -> Bilateral -> LAB CLAHE"]
    I --> T["threshold_benchmark.py"]
    T --> T1["Fixed / Otsu / Triangle / Adaptive Mean & Gauss"]
```

| 스크립트 | 기본 입력 | 주요 CLI 옵션 | 사용 이유 · 한계/보완 |
| :--- | :--- | :--- | :--- |
| [lowlight_denoiser.py](./lowlight_denoiser.py) | `part_lowlight.png` | `--input`, `--gamma`, `--clip`, `--out-dir` | 저조도 라인 부품의 결함 대비를 색 왜곡 없이 복원 (고해상도 실시간 적용 시 Bilateral 속도 주의) |
| [threshold_benchmark.py](./threshold_benchmark.py) | `part_lowlight.png` | `--input`, `--repeats`, `--out-dir` | 5종 이진화의 분리율·속도를 동일 입력으로 정량 비교 (합성 기준이므로 현장 조명 재측정 필요) |

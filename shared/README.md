# 공통 모듈 허브 (`shared/`)

모든 챕터가 공통으로 재사용하는 경로/시드 설정 및 헤드리스 시각화 헬퍼입니다.

## 1. 모듈 의존 관계

```mermaid
flowchart LR
    S["chapters/ch0X"] --> C["shared/config.py"]
    S --> V["shared/viz_utils.py"]
    C --> G["data/generate_samples.py"]
```

## 2. 제공 모듈 목록

| 모듈 | 주요 심볼 | 역할 |
| :--- | :--- | :--- |
| [config.py](config.py) | `REPO_ROOT`, `SAMPLES_DIR`, `OUTPUT_DIR`, `set_seed`, `ensure_samples` | 경로 관리 및 샘플 자동 생성 보장 |
| [viz_utils.py](viz_utils.py) | `bgr_to_rgb`, `gray_to_rgb`, `save_image`, `save_comparison_grid`, `draw_labeled_boxes` | `imshow` 없는 헤드리스 시각화 및 파일 저장 |

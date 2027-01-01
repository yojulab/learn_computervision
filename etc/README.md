# 레거시 보관 디렉터리 (`etc/`)

Book 2 표준 명세(`learn_cv_preprocessing`) 재편 이전의 챕터, 공유 유틸리티, 샘플 이미지를 유실 없이 보관합니다.

```mermaid
flowchart LR
    OLD["기존 저장소 자산"] --> LC["legacy_chapters/"]
    OLD --> LS["legacy_shared/"]
    OLD --> LD["legacy_datas/"]
```

| 경로 | 보관 내용 |
| :--- | :--- |
| `legacy_chapters/` | 재편 이전 `ch01_beginner_*` ~ `ch09_modern_*` 챕터 |
| `legacy_shared/` | 기존 `cv_backend.py`, `dataset_hub.py`, `env_config.py` |
| `legacy_datas/` | 기존 `annotations/`, `images/`, `raw_16bit/`, `raw_8bit/`, `shards/` |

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
| [viz_utils.py](viz_utils.py) | `bgr_to_rgb`, `gray_to_rgb`, `save_image`, `save_comparison_grid`, `draw_labeled_boxes` | GUI 창 없이 헤드리스 시각화 및 파일 저장 |

## 3. 공통 모듈 분리 이유 및 한계

- **사용 이유**: 챕터마다 경로 처리·시드 고정·BGR→RGB 변환·비교 그리드 저장 로직을 중복 작성하면, 경로 오류나 채널 반전 실수가 반복됩니다. `shared/`로 공통화해 Docker/CI/Colab 어디서나 동일하게 동작하도록 합니다.
- **해결하는 실무 문제**: 헤드리스 서버 환경의 GUI 크래시를 원천 차단하고, 원본(`data/samples/`)과 산출물(`output/`)을 분리해 데이터 훼손을 예방합니다.
- **운영 환경 한계**: 현재 구현은 단일 로컬 파일 시스템과 소규모 시각화 저장에 최적화되어 있습니다. 수십만 장 이상 프로덕션 파이프라인에서는 클라우드 오브젝트 스토리지(S3/GCS), 비동기 저장 워커, 구조화 로깅/모니터링 연동이 추가로 필요합니다.

# ch06. 동기화 증강 엔진, 라벨 검증, 자동 라벨 클리닝 및 WebDataset 스트리밍

## 1. 단원 학습 목표 & 아키텍처 위치

- 이미지·바운딩박스·마스크를 동시에 변환하는 **2x2 Mosaic / MixUp / CutMix** 동기화 증강 엔진을 구현합니다.
- 실제 `coco_instances.json` 및 `yolo_labels/*.txt`를 스캔해 **범위 초과·음수 크기·미정의 클래스**를 자동 적발합니다.
- `auto_label_candidates.jsonl`에서 **신뢰도/엔트로피 트리아지 + 코사인 중복 제거 + 이상치 클리닝**을 수행하고, `industrial_shard_000.tar` **WebDataset 샤드를 스트리밍 배치로 로드**합니다.

| 트랙 구분 | 위치 | 대응 세션 | 핵심 기술 |
| :--- | :--- | :--- | :--- |
| **Stage B · 최신 실무** | `chapters/ch06_modern_sync_aug_validation_webdataset/` | B5 · B6 | Mosaic/CutMix/MixUp, COCO/YOLO 검증, 트리아지·중복 제거, WebDataset |

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    RAW["PCB + Defect Plate"] --> AUG["Mosaic / MixUp / CutMix (동기화)"]
    LBL["COCO JSON / YOLO TXT"] --> VAL["라벨 무결성 검증기"]
    JNL["auto_label_candidates.jsonl"] --> CLN["엔트로피 트리아지 / 중복·이상치 제거"]
    TAR["industrial_shard_000.tar"] --> WDS["WebDataset 스트리밍 NCHW 배치"]
    WDS --> OUT["data/outputs/ch06_mosaic_cutmix_shard.png"]
```

## 3. 디렉터리 및 소스 파일 구조

```text
chapters/ch06_modern_sync_aug_validation_webdataset/
├── __init__.py
├── README.md
├── 01_beginner.py                      # 동기 Flip, YOLO 범위 검증, .tar 샤드 순차 읽기
├── 02_expert.py                        # Mosaic/CutMix, COCO/YOLO 검증, 트리아지/중복 제거, WebDataset
├── step01_mosaic_cutmix_box_sync.py    # [단독 실습] 2x2 Mosaic / MixUp / CutMix 좌표·가중치 동기화
├── step02_coco_yolo_label_validator.py # [단독 실습] COCO JSON / YOLO TXT 오염 라벨 자동 적발
├── step03_vlm_autolabel_triage_dedup.py# [단독 실습] 엔트로피 트리아지 + 코사인 중복·Z-score 이상치 제거
├── step04_webdataset_tar_streaming.py  # [단독 실습] .tar 샤드 인메모리 스트리밍 NCHW 미니배치
├── lab_minimal.ipynb                   # 입문/심화 결과 비교 최소 노트북 (4셀)
└── test_ch06.py                        # pytest 자동 검증
```

### 기능별 단독 실습 파일 (`step01` ~ `step04`)

| 단계 | 파일명 | 핵심 학습 내용 | 직접 실행 명령어 |
| :---: | :--- | :--- | :--- |
| `step01` | `step01_mosaic_cutmix_box_sync.py` | 4분할 `Mosaic(2x2)` 박스·마스크 오프셋 동기화 및 `MixUp`/`CutMix` 면적 비율 가중치 갱신 | `python chapters/ch06_modern_sync_aug_validation_webdataset/step01_mosaic_cutmix_box_sync.py` |
| `step02` | `step02_coco_yolo_label_validator.py` | `coco_instances.json` 및 `yolo_labels/*.txt`(`sample_03_corrupt.txt`) 범위 초과·음수·미정의 클래스 적발 | `python chapters/ch06_modern_sync_aug_validation_webdataset/step02_coco_yolo_label_validator.py` |
| `step03` | `step03_vlm_autolabel_triage_dedup.py` | `auto_label_candidates.jsonl` 엔트로피 트리아지(Auto-Accept/Review) 및 코사인 중복·이상치 제거 | `python chapters/ch06_modern_sync_aug_validation_webdataset/step03_vlm_autolabel_triage_dedup.py` |
| `step04` | `step04_webdataset_tar_streaming.py` | `industrial_shard_000.tar`에서 디스크 해제 없이 `png`·`cls`·`json` 스트리밍 NCHW 배치 생성 | `python chapters/ch06_modern_sync_aug_validation_webdataset/step04_webdataset_tar_streaming.py` |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh --profile app up -d
./run.sh exec app python chapters/ch06_modern_sync_aug_validation_webdataset/01_beginner.py
./run.sh exec app python chapters/ch06_modern_sync_aug_validation_webdataset/02_expert.py
./run.sh exec app python chapters/ch06_modern_sync_aug_validation_webdataset/step01_mosaic_cutmix_box_sync.py
./run.sh exec app pytest chapters/ch06_modern_sync_aug_validation_webdataset -v
```

### 로컬 실행 (`PYTHONPATH` 불필요)
```bash
python chapters/ch06_modern_sync_aug_validation_webdataset/01_beginner.py
python chapters/ch06_modern_sync_aug_validation_webdataset/02_expert.py
python chapters/ch06_modern_sync_aug_validation_webdataset/step01_mosaic_cutmix_box_sync.py
python chapters/ch06_modern_sync_aug_validation_webdataset/step02_coco_yolo_label_validator.py
python chapters/ch06_modern_sync_aug_validation_webdataset/step03_vlm_autolabel_triage_dedup.py
python chapters/ch06_modern_sync_aug_validation_webdataset/step04_webdataset_tar_streaming.py
pytest chapters/ch06_modern_sync_aug_validation_webdataset -v
```

### AI CLI 추천 프롬프트
1. `sample_03_corrupt.txt`에서 검출된 3가지 라벨 오류를 수정했을 때 `yolo_error_count` 변화를 확인해줘.
2. `triage_and_clean_jsonl`의 `dup_cos_thresh`를 0.98에서 0.90으로 낮췄을 때 `clean_remaining` 변화를 비교해줘.
3. 수백만 장 비전 데이터를 소형 PNG 파일 대신 WebDataset `.tar` 샤드로 저장하는 I/O 이점을 설명해줘.

## 5. 핵심 체크리스트 & 실무 팁

- [ ] `yolo_valid_files == 3`, `yolo_error_count == 3`으로 오염 라벨이 정확히 적발되었는가?
- [ ] `dedup_removed == 3`으로 JSONL에 심어둔 근접 중복 3쌍이 모두 제거되었는가?
- [ ] `industrial_shard_000.tar`가 `[4, 3, 32, 32]` 미니배치 2개로 스트리밍 로딩되었는가?

> **💡 실무 팁 (Production Tip):** 임베딩 기반 중복 제거는 반드시 Train/Val 분할 **이전**에 수행해야 동일한 이미지가 검증 세트에 유입되는 데이터 누수(Leakage)를 원천 차단할 수 있습니다.

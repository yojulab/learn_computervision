# ch04. 동기 증강 엔진 및 데이터 중심 품질 클리닝

## 1. 단원 학습 목표 & 아키텍처 위치

- Bbox/Mask가 동기화된 Mosaic(4분할)·MixUp·CutMix 증강, 신뢰도/엔트로피 기반 자동 라벨 트리아지 게이트, 코사인 유사도 중복 제거 및 이상치 필터링을 구현합니다.
- 본 단원은 **오프라인 결정론 환경(`RANDOM_SEED=42`)** 에서 외부 API 키나 GPU 없이 즉시 실행·검증할 수 있도록 구성되어 있습니다.
- `01_beginner.py`(핵심 원리 최소 구현) → `02_expert.py`(Pydantic 검증·정량 지표·실무 패턴) → `test_ch04.py`(자동 회귀 검증) 순서로 학습합니다.

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    DATA["이미지 + Bbox + Mask"] --> AUG["Mosaic / MixUp / CutMix"]
    PROB["모델 예측 확률"] --> TRI["신뢰도 / 엔트로피 트리아지"]
    EMB["임베딩 벡터"] --> CLN["코사인 중복 / Z-score 이상치 제거"]
```

## 3. 디렉터리 및 소스 파일 구조

```text
chapters/ch04_modern_sync_augmentation_datacentric/
├── __init__.py
├── README.md
├── 01_beginner.py      # 핵심 개념 최소 동작 코드 (run_beginner)
├── 02_expert.py        # 검증·정량 지표 포함 실무 코드 (run_expert)
├── lab_minimal.ipynb   # 입문/심화 결과 비교 노트북
└── test_ch04.py         # pytest 자동 검증
```

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh --profile app up -d
./run.sh exec app python chapters/ch04_modern_sync_augmentation_datacentric/01_beginner.py
./run.sh exec app python chapters/ch04_modern_sync_augmentation_datacentric/02_expert.py
./run.sh exec app pytest chapters/ch04_modern_sync_augmentation_datacentric -v
```

### 로컬 실행
```bash
PYTHONPATH=. python chapters/ch04_modern_sync_augmentation_datacentric/01_beginner.py
PYTHONPATH=. python chapters/ch04_modern_sync_augmentation_datacentric/02_expert.py
PYTHONPATH=. pytest chapters/ch04_modern_sync_augmentation_datacentric -v
```

### AI CLI 추천 프롬프트
1. CutMix에서 잘라낸 면적 비율에 맞춰 소프트 라벨 `lam_adj`를 보정해야 하는 이유를 설명해줘.
2. 엔트로피 트리아지 게이트의 임계값을 조정해 `human_review` 비율을 30% 이내로 맞추는 전략을 제안해줘.
3. 중복 제거 시 코사인 유사도 임계값 0.98과 0.90의 데이터 다양성 차이를 비교해줘.

## 5. 핵심 체크리스트 & 실무 팁

- [x] 기하 증강 시 이미지·bbox·마스크는 항상 단일 변환 객체로 동기화해야 라벨 오염을 막을 수 있습니다.
- [x] 고신뢰도 오탐을 걸러내기 위해 max-probability와 함께 Shannon Entropy를 동시에 검사합니다.
- [x] 임베딩 기반 중복 제거는 학습/검증 분할 전에 수행해 데이터 누수(Leakage)를 차단합니다.

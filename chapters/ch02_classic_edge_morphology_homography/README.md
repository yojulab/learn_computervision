# ch02. 엣지 검출, 모폴로지 연산 및 호모그래피 정합

## 1. 단원 학습 목표 & 아키텍처 위치

- Sobel/Canny(NMS+이중 임계값 히스테리시스), 침식/팽창/열림/닫힘 모폴로지, 정규화 DLT+RANSAC 호모그래피 추정 및 투시 변환을 실습합니다.
- 본 단원은 **오프라인 결정론 환경(`RANDOM_SEED=42`)** 에서 외부 API 키나 GPU 없이 즉시 실행·검증할 수 있도록 구성되어 있습니다.
- `01_beginner.py`(핵심 원리 최소 구현) → `02_expert.py`(Pydantic 검증·정량 지표·실무 패턴) → `test_ch02.py`(자동 회귀 검증) 순서로 학습합니다.

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    IMG["그레이 영상"] --> EDGE["Sobel / Canny (NMS+Hysteresis)"]
    IMG --> MORPH["Erode / Dilate / Open / Close"]
    PTS["대응점 쌍 (Outlier 포함)"] --> RANSAC["DLT + RANSAC Homography"]
    RANSAC --> WARP["투시 변환 (Warp)"]
```

## 3. 디렉터리 및 소스 파일 구조

```text
chapters/ch02_classic_edge_morphology_homography/
├── __init__.py
├── README.md
├── 01_beginner.py      # 핵심 개념 최소 동작 코드 (run_beginner)
├── 02_expert.py        # 검증·정량 지표 포함 실무 코드 (run_expert)
├── lab_minimal.ipynb   # 입문/심화 결과 비교 노트북
└── test_ch02.py         # pytest 자동 검증
```

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh --profile app up -d
./run.sh exec app python chapters/ch02_classic_edge_morphology_homography/01_beginner.py
./run.sh exec app python chapters/ch02_classic_edge_morphology_homography/02_expert.py
./run.sh exec app pytest chapters/ch02_classic_edge_morphology_homography -v
```

### 로컬 실행
```bash
PYTHONPATH=. python chapters/ch02_classic_edge_morphology_homography/01_beginner.py
PYTHONPATH=. python chapters/ch02_classic_edge_morphology_homography/02_expert.py
PYTHONPATH=. pytest chapters/ch02_classic_edge_morphology_homography -v
```

### AI CLI 추천 프롬프트
1. Canny 히스테리시스에서 `canny_low`와 `canny_high` 비율을 바꿔 엣지 연결성을 분석해줘.
2. 이상치 비율(`outlier_ratio`)을 0.4로 올렸을 때 RANSAC 반복 횟수 공식을 계산해줘.
3. 열림(Opening)과 닫힘(Closing) 적용 순서에 따른 미세 노이즈 제거 차이를 설명해줘.

## 5. 핵심 체크리스트 & 실무 팁

- [x] DLT 호모그래피는 반드시 좌표 정규화(Hartley Normalization)를 선행해야 수치 안정성이 보장됩니다.
- [x] RANSAC 반복 횟수는 이상치 비율이 커질수록 기하급수적으로 증가합니다.
- [x] Opening(침식→팽창)은 배경 점 노이즈 제거, Closing(팽창→침식)은 객체 내부 구멍 메우기에 적합합니다.

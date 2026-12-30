# ch01. 고전 색공간 변환, 공간 필터링 및 이진화

## 1. 단원 학습 목표 & 아키텍처 위치

- RGB→Gray/HSV 색공간 변환, Gaussian/Median/Bilateral 필터링, HE/CLAHE 대비 향상, Otsu 및 적응형 이진화를 구현합니다.
- 본 단원은 **오프라인 결정론 환경(`RANDOM_SEED=42`)** 에서 외부 API 키나 GPU 없이 즉시 실행·검증할 수 있도록 구성되어 있습니다.
- `01_beginner.py`(핵심 원리 최소 구현) → `02_expert.py`(Pydantic 검증·정량 지표·실무 패턴) → `test_ch01.py`(자동 회귀 검증) 순서로 학습합니다.

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    IN["합성 RGB 영상"] --> CS["RGB to Gray / HSV"]
    CS --> FL["Median / Gaussian / Bilateral"]
    FL --> CE["HE / CLAHE"]
    CE --> BN["Otsu / Adaptive 이진화"]
```

## 3. 디렉터리 및 소스 파일 구조

```text
chapters/ch01_classic_color_filter_binarization/
├── __init__.py
├── README.md
├── 01_beginner.py      # 핵심 개념 최소 동작 코드 (run_beginner)
├── 02_expert.py        # 검증·정량 지표 포함 실무 코드 (run_expert)
├── lab_minimal.ipynb   # 입문/심화 결과 비교 노트북
└── test_ch01.py         # pytest 자동 검증
```

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh --profile app up -d
./run.sh exec app python chapters/ch01_classic_color_filter_binarization/01_beginner.py
./run.sh exec app python chapters/ch01_classic_color_filter_binarization/02_expert.py
./run.sh exec app pytest chapters/ch01_classic_color_filter_binarization -v
```

### 로컬 실행
```bash
PYTHONPATH=. python chapters/ch01_classic_color_filter_binarization/01_beginner.py
PYTHONPATH=. python chapters/ch01_classic_color_filter_binarization/02_expert.py
PYTHONPATH=. pytest chapters/ch01_classic_color_filter_binarization -v
```

### AI CLI 추천 프롬프트
1. `02_expert.py`의 Bilateral 필터 반경을 3으로 확장하고 PSNR 변화를 비교해줘.
2. `clahe_enhance`에서 `clip_limit` 변화(1.5 vs 3.0)가 배경 노이즈 증폭에 미치는 영향을 설명해줘.
3. 불균일 조명이 심한 입력에서 Otsu와 적응형 임계처리의 차이를 요약해줘.

## 5. 핵심 체크리스트 & 실무 팁

- [x] 소금-후추(Salt & Pepper) 노이즈에는 Gaussian보다 Median 필터를 선적용합니다.
- [x] CLAHE의 `clip_limit`이 과도하면 저대비 영역의 센서 노이즈가 증폭됩니다.
- [x] 조명 구배가 존재하는 산업 영상에서는 전역 Otsu보다 적응형 이진화가 유리합니다.

# ch03. 현대 텐서 파이프라인, 영상 복원 및 Letterbox 역변환

## 1. 단원 학습 목표 & 아키텍처 위치

- 16-bit 산업 영상 퍼센타일 스케일링과 NCHW 배치 정규화, Haar 웨이블릿 디노이징(PSNR/SSIM), 시드 프롬프트 마스크(SAM 스타일), Letterbox 리사이즈와 bbox 역변환을 구현합니다.
- 본 단원은 **오프라인 결정론 환경(`RANDOM_SEED=42`)** 에서 외부 API 키나 GPU 없이 즉시 실행·검증할 수 있도록 구성되어 있습니다.
- `01_beginner.py`(핵심 원리 최소 구현) → `02_expert.py`(Pydantic 검증·정량 지표·실무 패턴) → `test_ch03.py`(자동 회귀 검증) 순서로 학습합니다.

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    RAW["16-bit 배치 영상"] --> NORM["Percentile Scale + NCHW"]
    RAW --> DEN["Haar Wavelet Denoise (PSNR/SSIM)"]
    DEN --> ROI["SAM Seed Mask vs Classic ROI"]
    NORM --> LB["Letterbox + Bbox 역변환"]
```

## 3. 디렉터리 및 소스 파일 구조

```text
chapters/ch03_modern_tensor_pipeline_restoration/
├── __init__.py
├── README.md
├── 01_beginner.py      # 핵심 개념 최소 동작 코드 (run_beginner)
├── 02_expert.py        # 검증·정량 지표 포함 실무 코드 (run_expert)
├── lab_minimal.ipynb   # 입문/심화 결과 비교 노트북
└── test_ch03.py         # pytest 자동 검증
```

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh --profile app up -d
./run.sh exec app python chapters/ch03_modern_tensor_pipeline_restoration/01_beginner.py
./run.sh exec app python chapters/ch03_modern_tensor_pipeline_restoration/02_expert.py
./run.sh exec app pytest chapters/ch03_modern_tensor_pipeline_restoration -v
```

### 로컬 실행
```bash
PYTHONPATH=. python chapters/ch03_modern_tensor_pipeline_restoration/01_beginner.py
PYTHONPATH=. python chapters/ch03_modern_tensor_pipeline_restoration/02_expert.py
PYTHONPATH=. pytest chapters/ch03_modern_tensor_pipeline_restoration -v
```

### AI CLI 추천 프롬프트
1. 16-bit 영상에서 min-max 정규화 대신 1~99 percentile 스케일링이 유리한 이유를 설명해줘.
2. Letterbox 패딩 좌표를 원본 이미지 좌표로 되돌릴 때 클리핑이 필요한 경계 조건을 점검해줘.
3. `haar_soft_denoise_2d`의 임계값 `thresh` 변화에 따른 PSNR/SSIM 트레이드오프를 분석해줘.

## 5. 핵심 체크리스트 & 실무 팁

- [x] 산업용 카메라의 핫픽셀(65535)은 단순 min-max 정규화 시 전체 다이내믹 레인지를 붕괴시킵니다.
- [x] 탐지 추론 후 bbox는 반드시 Letterbox의 `(pad_left, pad_top)`을 빼고 `scale`로 나누어 복원합니다.
- [x] PSNR이 높더라도 구조적 블러가 생기면 SSIM은 떨어질 수 있으므로 두 지표를 함께 봅니다.

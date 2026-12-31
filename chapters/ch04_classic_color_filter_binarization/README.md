# ch01. 고전 색공간 변환, 공간 필터링 및 이진화

## 1. 단원 학습 목표 & 아키텍처 위치

- 실제 산업 영상(`data/raw_8bit/pcb_uneven_light.png`)에서 **RGB/BGR/Gray/HSV/CIE LAB** 색공간 변환 및 HSV 마스킹을 구현합니다.
- **평균·가우시안·미디언·양방향(Bilateral)** 4종 공간 필터의 노이즈 제거(PSNR)와 에지 보존성을 정량 비교합니다.
- 불균일 조명 환경에서 **HE vs CLAHE**, **전역 Otsu vs 적응형 이진화**의 차이를 확인하고 비교 이미지를 저장합니다.

| 트랙 구분 | 위치 | 대응 세션 | 핵심 기술 |
| :--- | :--- | :--- | :--- |
| **Stage A · 고전 기반** | `chapters/ch04_classic_color_filter_binarization/` | A1 · A2 · A3 | RGB/BGR/HSV/LAB, 4종 필터, HE/CLAHE, Otsu/Adaptive |

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    RAW["pcb_uneven_light.png (8-bit RGB)"] --> CS["RGB / BGR / Gray / HSV / CIE LAB"]
    CS --> FL["Mean / Median / Gaussian / Bilateral"]
    FL --> CE["HE vs CLAHE 대비 향상"]
    CE --> BN["Otsu vs Adaptive 이진화"]
    BN --> OUT["data/outputs/ch01_classic_preprocess.png"]
```

## 3. 디렉터리 및 소스 파일 구조

```text
chapters/ch04_classic_color_filter_binarization/
├── __init__.py
├── README.md
├── 01_beginner.py      # 핵심 색공간/필터/Otsu 최소 구현
├── 02_expert.py        # CIE-LAB·Bilateral·CLAHE·Adaptive 및 비교 PNG 저장
├── step01_color_spaces_rgb_hsv_lab.py       # RGB/BGR·Gray·HSV·CIE-LAB 및 납땜 패드 마스크
├── step02_spatial_filters_denoise.py        # Mean·Gaussian·Median·Bilateral 4종 필터 비교
├── step03_histogram_he_vs_clahe.py          # 전역 HE vs 타일 분할 CLAHE 대비 개선 비교
├── step04_otsu_vs_adaptive_threshold.py     # 전역 Otsu vs 지역 평균 적응형 이진화 비교
├── lab_minimal.ipynb   # 입문/심화 결과 비교 최소 노트북 (4셀)
└── test_ch01.py        # pytest 자동 검증
```

### 기능별 개별 실습 스크립트 (`step01` ~ `step04`)
| 파일명 | 핵심 기능 | 주요 입력 |
| :--- | :--- | :--- |
| `step01_color_spaces_rgb_hsv_lab.py` | RGB/BGR 채널 순서 확인, Gray·HSV·CIE-LAB 변환 및 납땜 패드 HSV 마스크 추출 | `data/raw_8bit/pcb_uneven_light.png` |
| `step02_spatial_filters_denoise.py` | 가우시안+S&P 복합 노이즈 대상 Mean/Gaussian/Median/Bilateral 노이즈 제거 및 에지 보존 비교 | `data/raw_8bit/pcb_uneven_light.png` |
| `step03_histogram_he_vs_clahe.py` | 전역 히스토그램 평활화(HE) vs 타일 분할 클립 리미트 CLAHE 국소 대비 개선 비교 | `data/raw_8bit/pcb_uneven_light.png` |
| `step04_otsu_vs_adaptive_threshold.py` | 좌우 조명 구배 PCB에서 전역 Otsu 이진화 vs 지역 평균 적응형 이진화(Adaptive) 비교 | `data/raw_8bit/pcb_uneven_light.png` |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh --profile app up -d
./run.sh exec app python chapters/ch04_classic_color_filter_binarization/01_beginner.py
./run.sh exec app python chapters/ch04_classic_color_filter_binarization/02_expert.py
./run.sh exec app pytest chapters/ch04_classic_color_filter_binarization -v
```

### 로컬 실행 (`PYTHONPATH` 불필요)
```bash
python chapters/ch04_classic_color_filter_binarization/01_beginner.py
python chapters/ch04_classic_color_filter_binarization/02_expert.py
python chapters/ch04_classic_color_filter_binarization/step01_color_spaces_rgb_hsv_lab.py
python chapters/ch04_classic_color_filter_binarization/step02_spatial_filters_denoise.py
python chapters/ch04_classic_color_filter_binarization/step03_histogram_he_vs_clahe.py
python chapters/ch04_classic_color_filter_binarization/step04_otsu_vs_adaptive_threshold.py
pytest chapters/ch04_classic_color_filter_binarization -v
```

### AI CLI 추천 프롬프트
1. `02_expert.py`의 `bilateral_sigma_range`를 10, 25, 60으로 바꿨을 때 `edge_preservation` 변화를 표로 정리해줘.
2. `rgb_to_gray_hsv_lab`의 HSV 마스크 범위를 조정해 PCB의 녹색 배경만 분리해줘.
3. `data/outputs/ch01_classic_preprocess.png`에서 Otsu와 Adaptive 이진화의 좌측 암부 차이를 설명해줘.

## 5. 핵심 체크리스트 & 실무 팁

- [ ] `pcb_uneven_light.png`의 Salt & Pepper 노이즈에 Median 선적용 효과를 수치로 확인했는가?
- [ ] Bilateral 필터의 에지 보존 지수가 Gaussian 필터보다 높게 유지됨을 확인했는가?
- [ ] CIE `L*` 채널이 조명 강도와 색상(`a*`, `b*`)을 분리하는 이유를 설명할 수 있는가?

> **💡 실무 팁 (Production Tip):** 조명 편차가 큰 제조 라인에서는 `RGB`에서 바로 임계값을 잡지 말고 `CIE LAB`의 `L*` 채널에 CLAHE를 적용한 뒤 적응형 이진화를 결합하면 검출 안정성이 크게 높아집니다.

# ch02. 엣지 검출, 모폴로지, 외곽선(Contour) 및 호모그래피 정합

## 1. 단원 학습 목표 & 아키텍처 위치

- `defect_plate.png`에서 **Sobel · Laplacian · Canny(NMS + 이중 임계 히스테리시스)** 에지 검출을 비교합니다.
- 침식·팽창·열림·닫힘 모폴로지 정제 후 **연결 컴포넌트 기반 Contour(면적·둘레·원형도)** 특징을 추출합니다.
- `tilted_nameplate.png`와 `nameplate_corners.json`으로 **방사 왜곡 보정, Harris+BRIEF 해밍 매칭, DLT+RANSAC Homography 정면 보정**을 구현합니다.

| 트랙 구분 | 위치 | 대응 세션 | 핵심 기술 |
| :--- | :--- | :--- | :--- |
| **Stage A · 고전 기반** | `chapters/ch05_classic_edge_morphology_homography/` | A4 · A5 | Sobel/Laplacian/Canny, 모폴로지, Contour, Harris/BRIEF, RANSAC Homography |

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    DEF["defect_plate.png"] --> EDGE["Sobel / Laplacian / Canny"]
    EDGE --> MORPH["Erosion / Dilation / Open / Close"]
    MORPH --> CNT["Contour 추출 (면적 · 원형도)"]
    TILT["tilted_nameplate.png"] --> MATCH["Harris + BRIEF 해밍 매칭"]
    MATCH --> HOM["DLT + RANSAC Homography 보정"]
    HOM --> OUT["data/outputs/ch02_edge_contour_homography.png"]
```

## 3. 디렉터리 및 소스 파일 구조

```text
chapters/ch05_classic_edge_morphology_homography/
├── __init__.py
├── README.md
├── 01_beginner.py      # Sobel/Laplacian·열림/닫힘·DLT 기본 구현
├── 02_expert.py        # Canny·Contour·왜곡보정·BRIEF 매칭·RANSAC 및 비교 PNG
├── step01_gradient_and_canny_edge.py             # Sobel/Laplacian & Canny 4단계 에지 검출
├── step02_morphology_and_contours.py             # 침식·팽창·열기·닫기 & Contour 특징 추출
├── step03_hough_straight_lines.py                # Hesse 표준형 누적 투표 직선 검출
├── step04_harris_brief_ransac_homography.py      # 방사왜곡 보정·Harris+BRIEF·DLT+RANSAC 정합
├── lab_minimal.ipynb   # 입문/심화 결과 비교 최소 노트북 (4셀)
└── test_ch02.py        # pytest 자동 검증
```

### 기능별 개별 실습 스크립트 (`step01` ~ `step04`)
| 파일명 | 핵심 기능 | 주요 입력 |
| :--- | :--- | :--- |
| `step01_gradient_and_canny_edge.py` | Sobel(1차)·Laplacian(2차) 및 Canny 4단계(스무딩→그래디언트→NMS→히스테리시스) 픽셀 수 비교 | `data/raw_8bit/defect_plate.png` |
| `step02_morphology_and_contours.py` | 침식·팽창·열기(외부 잡점 제거)·닫기(내부 핀홀 메움) 및 Contour(면적·둘레·원형도·박스) 추출 | `data/raw_8bit/defect_plate.png` |
| `step03_hough_straight_lines.py` | 에지 추출 후 Hesse 표준형($x \cos\theta + y \sin\theta = \rho$) 누적 배열 피크 탐색 직선 검출 | `data/images/lines.png` |
| `step04_harris_brief_ransac_homography.py` | 방사 왜곡 보정, Harris+64-bit BRIEF 해밍 비율 매칭, 25% 이상치 환경 정규화 DLT+RANSAC 보정 | `data/raw_8bit/tilted_nameplate.png`, `data/annotations/nameplate_corners.json` |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh --profile app up -d
./run.sh exec app python chapters/ch05_classic_edge_morphology_homography/01_beginner.py
./run.sh exec app python chapters/ch05_classic_edge_morphology_homography/02_expert.py
./run.sh exec app pytest chapters/ch05_classic_edge_morphology_homography -v
```

### 로컬 실행 (`PYTHONPATH` 불필요)
```bash
python chapters/ch05_classic_edge_morphology_homography/01_beginner.py
python chapters/ch05_classic_edge_morphology_homography/02_expert.py
python chapters/ch05_classic_edge_morphology_homography/step01_gradient_and_canny_edge.py
python chapters/ch05_classic_edge_morphology_homography/step02_morphology_and_contours.py
python chapters/ch05_classic_edge_morphology_homography/step03_hough_straight_lines.py
python chapters/ch05_classic_edge_morphology_homography/step04_harris_brief_ransac_homography.py
pytest chapters/ch05_classic_edge_morphology_homography -v
```

### AI CLI 추천 프롬프트
1. `defect_plate.png`에서 `canny_low`와 `canny_high`를 바꿔 미세 스크래치 검출 민감도 변화를 분석해줘.
2. `ransac_homography`에서 이상치 비율을 40%로 올렸을 때 `ransac_inliers`와 재투영 오차가 어떻게 변하는지 실험해줘.
3. `radial_undistort`의 `k1` 부호(배럴 vs 핀쿠션 왜곡)에 따른 이미지 변화를 설명해줘.

## 5. 핵심 체크리스트 & 실무 팁

- [ ] 열림(Opening)으로 외부 잡점을 제거하고 닫힘(Closing)으로 내부 핀홀을 메우는 순서를 이해했는가?
- [ ] Normalized DLT + RANSAC이 25% 이상치가 섞인 대응점에서도 안정적인 Homography를 추정함을 확인했는가?
- [ ] `data/outputs/ch02_edge_contour_homography.png`에서 기울어진 명판이 정면으로 보정되었는가?

> **💡 실무 팁 (Production Tip):** 실제 특징점 매칭에서는 `Lowe's Ratio Test`로 모호한 대응점을 1차 걸러낸 뒤 RANSAC으로 기하 일관성을 검증해야 오정합을 줄일 수 있습니다.

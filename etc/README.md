# `etc/` — 레거시 코드 및 보조 자료 아카이브 (`learn_computervision`)

권장 저장소 구조(`chapters/`, `data/`, `shared/`, `dockers/`, `.vscode/`, `etc/`)를 유지하기 위해, 기존 저장소의 원본 스크립트와 핵심 주제 외 메모를 이곳에 보관합니다.

## `etc/legacy_codes/` → 신규 커리큘럼 반영 매핑

| 원본 파일 (`etc/legacy_codes/`) | 핵심 내용 | 반영된 챕터 |
| :--- | :--- | :--- |
| `embossings.py` | 3×3 엠보싱 커널 2D 합성곱(`filter2D`, `+128` 오프셋) | [`ch00_foundation_digital_image_and_kernels`](../chapters/ch00_foundation_digital_image_and_kernels/README.md) |
| `blurrings_median.py` | `medianBlur` + 적응형 에지 마스크 + 에지 보존 필터(카툰화) | [`ch00_foundation_digital_image_and_kernels`](../chapters/ch00_foundation_digital_image_and_kernels/README.md) |
| `detect_straightlines_using_houghtransform.py` | `(ρ, θ)` Hesse 표준형 허프 변환 누적 공간 직선 검출 (`data/images/lines.png`) | [`ch02_classic_edge_morphology_homography`](../chapters/ch02_classic_edge_morphology_homography/README.md) |
| `Harris-Corner-Detector.py` | Harris 코너 응답식 $R = \det(M) - k \cdot \operatorname{trace}(M)^2$ 메모 | [`ch02_classic_edge_morphology_homography`](../chapters/ch02_classic_edge_morphology_homography/README.md) |
| `findHomography_with_matches_RANSAC_myface.py` | 특징점 매칭 + `findHomography` RANSAC 정합 | [`ch02_classic_edge_morphology_homography`](../chapters/ch02_classic_edge_morphology_homography/README.md) |

## 기타 아카이브 메모 (구 README / Wiki 비전 전처리 외 참고)
- **생성형 AI 프롬프트 메모 (구 `README.md` Midjourney 절)**:
  - `/imagine prompt kusama yayoi style artwork, beautiful woman writer a poet on the desk, in the cozy study room with large window, 1980s fashion, winter day, large patterns, graphic flower, complex, smooth, denoise, --ar 3:2 - V 4 --q 2`
- **Wiki 기본 원리(`Home.md`, `Convolution-연산.md`, `02.수학적-형태학.md`, `30.영상-전처리-에지검출.md`)**의 핵심 이론(삼원 자극, 휘도=조도×반사율, 나이퀴스트 표본화, 양자화, 모폴로지, Hesse 허프 직선, Harris/HOG/SIFT)은 `ch00`~`ch02` 실습 코드와 `README.md`로 통합되었습니다.

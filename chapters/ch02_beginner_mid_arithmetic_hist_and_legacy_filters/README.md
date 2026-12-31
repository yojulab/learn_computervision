# ch02. 산술 연산, 히스토그램 스트레칭 및 레거시 엠보싱·카툰 필터 (입문자 중)

## 1. 학습 목표
- **영상 산술과 포화 연산**: `uint8` 모듈로 오버플로우(Wrap-around)와 포화 연산(`cv2.add` / `np.clip`)의 차이를 이해하고, 명암비 조절(`scaleAdd`) 및 두 영상 알파 블렌딩(`addWeighted`)을 구현합니다.
- **히스토그램 분석과 스트레칭**: `cv2.calcHist`/`np.histogram` 256빈 분포를 직접 캔버스에 막대그래프로 렌더링하고, 히스토그램 스트레칭 전후 동적 범위 확장을 시각화합니다.
- **레거시 필터 원형 재현**: `etc/legacy_codes/embossings.py`의 양방향 엠보싱 + `np.maximum` 결합과 `etc/legacy_codes/blurrings_median.py`의 얇은 에지(`Canny`) vs 두꺼운 윤곽선(`medianBlur + adaptiveThreshold`) 카툰 필터를 현대화합니다.

## 2. 실습 데이터 (`data/`) & 레거시 참조 (`etc/legacy_codes/`)
| 경로 | 설명 |
| :--- | :--- |
| `data/raw_8bit/pcb_uneven_light.png` | 불균일 조명·노이즈가 포함된 128×128 산업 PCB 영상 |
| `data/raw_8bit/defect_plate.png` | 스크래치·핀홀 결함이 포함된 128×128 금속 검사 플레이트 영상 |
| `etc/legacy_codes/embossings.py` | 좌하향(`kernel1`)·우하향(`kernel2`) 양방향 엠보싱 및 최댓값 결합 원형 |
| `etc/legacy_codes/blurrings_median.py` | `Canny` 반전 얇은 에지 vs `medianBlur + adaptiveThreshold` 카툰 필터 원형 |

## 3. 고전/기초 vs 심화/실무 및 GUI 시각화 안내
| 구분 | 본 챕터(`ch02_beginner_mid_arithmetic_hist_and_legacy_filters`) | 후속 챕터 및 환경 안내 |
| :--- | :--- | :--- |
| **초점** | 포화 산술/블렌딩, 256빈 히스토그램 스트레칭, 양방향 엠보싱, 에지보존 카툰 필터 | `ch03`(물리 휘도 모델·표본화·양자화) → `ch04`(HSV/LAB 색공간·CLAHE·Otsu) |
| **Windows `cv2.imshow()` X11 안내** | `shared/cv_backend.py`가 `DISPLAY`를 자동 감지합니다. Windows Docker/WSL 환경에서는 VcXsrv(`DISPLAY=host.docker.internal:0.0`, "Disable access control" 체크) 또는 WSLg(`DISPLAY=:0`) 연결 시 `cv2.imshow()` 창이 자동으로 열리며, 테스트(`pytest`) 및 헤드리스 모드에서는 `data/outputs/*.png` 저장만 안전하게 수행합니다. |

## 4. 초급 / 전문가 / 노트북 / 기능별 스크립트 구성
| 파일명 | 역할 및 핵심 기능 | 주요 출력 |
| :--- | :--- | :--- |
| `01_beginner.py` | 입문자 중 핵심 통합: 포화 덧셈 vs 오버플로우, 알파 블렌딩, 스트레칭, 양방향 엠보싱 (`show_image` + `plot_and_show_panels`) | `data/outputs/ch02_beginner_summary.png` |
| `02_expert.py` | Pydantic 설정(`LegacyFilterConfig`) 기반 블렌딩/스트레칭/양방향 엠보싱/카툰 통합 파이프라인 | `data/outputs/ch02_expert_filters.png` |
| `lab_minimal.ipynb` | 4셀 경량 Jupyter 노트북 (`01_beginner.py`와 `02_expert.py` 비교 실행) | `sys.modules` 등록 후 동적 로드 |
| `step01_brightness_contrast_and_blending.py` | 포화 연산(`cv2.add`/`np.clip`) vs `uint8` 오버플로우, `scaleAdd` 명암비, `addWeighted` 알파 블렌딩 시각화 | `data/outputs/ch02_step01_arithmetic_blending.png` |
| `step02_draw_histogram_and_stretching.py` | 256빈 막대 히스토그램 직접 렌더링 + `matplotlib` 분포 플롯 및 스트레칭 전후 대비 비교 | `data/outputs/ch02_step02_histogram_stretching.png` |
| `step03_legacy_dual_embossing_max.py` | `embossings.py` 원형 재현 — 좌하향(`kernel1`)·우하향(`kernel2`) `filter2D + 128` 및 `np.maximum` 결합 비교 | `data/outputs/ch02_step03_dual_embossing_max.png` |
| `step04_legacy_cartoon_thin_vs_thick_edges.py` | `blurrings_median.py` 원형 재현 — `Canny` 얇은 에지 vs `medianBlur+adaptiveThreshold` 두꺼운 에지 및 `RECURS vs NORMCONV` 비교 | `data/outputs/ch02_step04_cartoon_edges.png` |

## 5. 로컬 & 테스트 실행 방법
```bash
# 로컬 직접 실행 (PYTHONPATH 불필요)
python chapters/ch02_beginner_mid_arithmetic_hist_and_legacy_filters/01_beginner.py
python chapters/ch02_beginner_mid_arithmetic_hist_and_legacy_filters/02_expert.py

# 기능별 개별 실습 스크립트 실행
python chapters/ch02_beginner_mid_arithmetic_hist_and_legacy_filters/step01_brightness_contrast_and_blending.py
python chapters/ch02_beginner_mid_arithmetic_hist_and_legacy_filters/step02_draw_histogram_and_stretching.py
python chapters/ch02_beginner_mid_arithmetic_hist_and_legacy_filters/step03_legacy_dual_embossing_max.py
python chapters/ch02_beginner_mid_arithmetic_hist_and_legacy_filters/step04_legacy_cartoon_thin_vs_thick_edges.py

# pytest 검증
pytest chapters/ch02_beginner_mid_arithmetic_hist_and_legacy_filters/test_ch02.py -v
```

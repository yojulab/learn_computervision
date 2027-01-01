# ch01. 영상 입출력, BGR/RGB 채널, ROI 인덱싱 및 캔버스 시각화 (입문자 초)

## 1. 학습 목표
- **영상 배열 구조 이해**: 디스크 이미지를 `np.ndarray`로 읽어 `shape(H, W, C)`, `dtype(uint8)`, 메모리 바이트 크기(`nbytes`)를 해석하고, OpenCV 기본 **BGR** 순서와 **RGB** 순서의 채널 반전 현상을 눈으로 확인합니다.
- **좌표계와 ROI 조작**: 그래픽스 좌표 `(x, y)`와 행렬 인덱싱 `[y, x]`의 차이를 구분하고, 관심영역(ROI) 통계 및 `255 - roi`(`cv2.subtract`) 밝기 반전을 실습합니다.
- **캔버스 드로잉·패딩·멀티 패널**: 빈 캔버스 위 도형/텍스트 드로잉, 5종 경계 패딩(`constant`, `replicate`, `reflect`, `wrap`, `reflect_101`), 서로 다른 크기·채널 영상을 한 화면에 스택·서브플롯으로 시각화합니다.

## 2. 실습 데이터 (`data/`)
| 경로 | 설명 |
| :--- | :--- |
| `data/raw_8bit/pcb_uneven_light.png` | 불균일 조명·구리 패턴·IC 패드가 포함된 128×128 산업 PCB 컬러 영상 |
| `data/raw_8bit/defect_plate.png` | 스크래치·핀홀 결함이 포함된 128×128 금속 검사 플레이트 영상 |
| `data/images/Edge_detection_betweenPixel_01.png` | 픽셀 격자 경계 설명 도식 영상 |
| `data/images/lines.png` | 직선 패턴 도식 영상 |

## 3. 고전/기초 vs 심화/실무 및 GUI 시각화 안내
| 구분 | 본 챕터(`ch01_beginner_low_image_io_and_pixel_canvas`) | 후속 챕터 및 환경 안내 |
| :--- | :--- | :--- |
| **초점** | 영상 로드(`imread`), 채널 순서(BGR↔RGB), `[y, x]` ROI, 도형 캔버스, 경계 패딩, 다중 패널 시각화 | `ch02`(산술/히스토그램/엠보싱·카툰 필터) → `ch03`(디지털 영상 물리 원리/합성곱) |
| **Windows `cv2.imshow()` X11 안내** | `shared/cv_backend.py`가 `DISPLAY`를 자동 프로빙합니다. Windows Docker/WSL 환경에서는 VcXsrv(`DISPLAY=host.docker.internal:0.0`, "Disable access control" 체크) 또는 WSLg(`DISPLAY=:0`) 연결 시 `cv2.imshow()` 창이 자동으로 뜨며, 헤드리스/테스트(`PYTEST_CURRENT_TEST`, `LECTURE_VISUAL_MODE=save`)에서는 Qt/XCB 충돌 없이 `data/outputs/*.png`로 안전 저장됩니다. |

## 4. 초급 / 전문가 / 노트북 / 기능별 스크립트 구성
| 파일명 | 역할 및 핵심 기능 | 주요 입출력 |
| :--- | :--- | :--- |
| `01_beginner.py` | 입문자용 핵심 요약: 영상 로드, BGR↔RGB 확인, ROI 반전, 기본 도형 드로잉 (`show_image` + `plot_and_show_panels`) | `data/outputs/ch01_beginner_summary.png` |
| `02_expert.py` | Pydantic 설정(`ImageIOConfig`) 기반 무결성/ROI/경계 패딩/히스토그램 통합 파이프라인 | `data/outputs/ch01_expert_io_canvas.png` |
| `lab_minimal.ipynb` | 4셀 경량 Jupyter 노트북 (`01_beginner.py`와 `02_expert.py` 단계별 실행) | `sys.modules` 등록 후 동적 로드 |
| `step01_imread_shape_and_bgr_rgb_imshow.py` | `pcb_uneven_light.png` & `Edge_detection_betweenPixel_01.png` 로드, `shape`/`dtype`/바이트 크기 확인 및 BGR↔RGB 채널 반전 시각화 | `data/outputs/ch01_step01_imread_bgr_rgb.png` |
| `step02_pixel_indexing_roi_and_invert.py` | `(x, y)` vs `[y, x]` 슬라이싱, 중앙 IC 패드 ROI 화소 통계 및 `255 - roi` 밝기 반전 시각화 | `data/outputs/ch01_step02_roi_and_invert.png` |
| `step03_canvas_drawing_and_borders.py` | 빈 캔버스 위 직선·사각형·원·다각형·텍스트 드로잉 및 5종 가장자리 패딩(`constant`, `replicate`, `reflect`, `wrap`, `reflect_101`) 비교 | `data/outputs/ch01_step03_canvas_and_borders.png` |
| `step04_multi_panel_visual_grid.py` | 흑백/컬러/해상도가 다른 영상을 리사이즈·스택(`hstack`/`vstack`)해 `cv2.imshow` + `matplotlib` 서브플롯·히스토그램으로 시각화 | `data/outputs/ch01_step04_multi_panel.png` |

## 5. 로컬 & 테스트 실행 방법
```bash
# 로컬 직접 실행 (PYTHONPATH 불필요)
python chapters/ch01_beginner_low_image_io_and_pixel_canvas/01_beginner.py
python chapters/ch01_beginner_low_image_io_and_pixel_canvas/02_expert.py

# 기능별 개별 실습 스크립트 실행
python chapters/ch01_beginner_low_image_io_and_pixel_canvas/step01_imread_shape_and_bgr_rgb_imshow.py
python chapters/ch01_beginner_low_image_io_and_pixel_canvas/step02_pixel_indexing_roi_and_invert.py
python chapters/ch01_beginner_low_image_io_and_pixel_canvas/step03_canvas_drawing_and_borders.py
python chapters/ch01_beginner_low_image_io_and_pixel_canvas/step04_multi_panel_visual_grid.py

# pytest 검증
pytest chapters/ch01_beginner_low_image_io_and_pixel_canvas/test_ch01.py -v
```

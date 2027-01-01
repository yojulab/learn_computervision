# ch00. 디지털 영상 기본 원리와 2D 합성곱 커널 (입문 기초)

## 1. 학습 목표
- **디지털 영상 물리·인지 원리**: 삼원 자극(RGB → 휘도 Y), 물리적 휘도 형성 모델($I = L \times R$), 동시대비(Simultaneous Contrast) 착시를 코드로 검증합니다.
- **표본화(Sampling)와 양자화(Quantization)**: 나이퀴스트-섀넌(Nyquist-Shannon) 표본화 미충족 시 발생하는 에일리어싱(Aliasing)과 가우시안 안티에일리어싱 효과를 비교하고, 비트 심도 축소(8-bit → 4-bit → 2-bit)에 따른 PSNR 저하를 수치화합니다.
- **2D 합성곱(Convolution) 직관**: 이전 저장소(`etc/legacy_codes/`)의 **엠보싱 커널(`embossings.py`)** 및 **중앙값 블러 기반 카툰 에지 보존 필터(`blurrings_median.py`)**를 실무형 파이프라인으로 재구성합니다.

## 2. 실습 데이터 (`data/`)
| 경로 | 설명 |
| :--- | :--- |
| `data/images/Edge_detection_betweenPixel_01.png` | 픽셀 격자 사이에서 에지가 형성되는 원리 설명 도식 (`datas/images`에서 이관) |
| `data/images/Edge_detection_betweenPixel_02.png` | 서브픽셀/인접 픽셀 경계 변화량 비교 도식 |
| `data/raw_8bit/pcb_uneven_light.png` | 불균일 조명·노이즈가 포함된 산업 PCB 영상 |

## 3. 고전/기초 vs 심화/실무 및 타 저장소 상호 연계
| 구분 | 본 챕터(`learn_computervision/ch00`) | 연계 저장소(`learn_opencv/ch00`) |
| :--- | :--- | :--- |
| **초점** | 영상 형성 물리 모델($I=L \times R$), 표본화/양자화, 2D 커널 수학 | OpenCV `Mat`, BGR↔RGB 채널, ROI, 도형 그리기, Bitwise 합성, `VideoCapture` |
| **실습 흐름** | `ch00` → `ch01`(색공간/필터/이진화) → `ch02`(Canny/Hough/Homography) | `ch00`(Mat/스트림) → `ch01`(Contour/Haar/차선/HSV 추적) → `ch02`(SORT) |

## 4. 초급 / 전문가 코드 설명
- **`01_beginner.py`**: `Edge_detection_betweenPixel_01.png`의 픽셀 경계 변화량 계산, `I = L × R` 복원 오차 확인, 4-bit vs 2-bit 양자화 PSNR 비교, 3×3 엠보싱 합성곱(`+128` 오프셋)을 최소 코드로 실행합니다.
- **`02_expert.py`**: Pydantic 설정(`FoundationConfig`)을 기반으로 동시대비 착시 패치 동일성 검증, 나이퀴스트 에일리어싱 감소율 측정, 다중 합성곱 커널(`emboss_1`, `emboss_2`, `sharpen`), 카툰 에지 보존 필터(`cv2.filter2D` / `scipy.ndimage.convolve` 자동 전환) 결과를 `data/outputs/ch00_foundation_kernels_grid.png`로 저장합니다.
- **`lab_minimal.ipynb`**: 4셀 경량 노트북으로 입문·전문가 함수를 나란히 비교 실행합니다.

### 기능별 개별 실습 스크립트 (`step01` ~ `step04`)
| 파일명 | 핵심 기능 | 주요 입력 |
| :--- | :--- | :--- |
| `step01_luminance_and_illusion.py` | 삼원 자극 RGB→휘도(Y), $I = L \times R$ 분해·복원, 동시대비 착시 패치 동일성 검증 | `data/raw_8bit/pcb_uneven_light.png` |
| `step02_sampling_nyquist_aliasing.py` | 픽셀 경계 수평 변화량 확인 및 고주파 줄무늬 에일리어싱 vs 가우시안 안티에일리어싱 비교 | `data/images/Edge_detection_betweenPixel_01.png`, `02.png` |
| `step03_bit_depth_quantization.py` | 8-bit → 6/4/2-bit 양자화에 따른 의사 윤곽(False Contour) 및 PSNR(dB) 정량 비교 | `data/raw_8bit/pcb_uneven_light.png` |
| `step04_convolution_emboss_cartoon.py` | 2D 합성곱(`cv2.filter2D`/`convolve`) 3×3 엠보싱(`+128`), 샤프닝, 중앙값 블러+에지 마스크 카툰 필터 | `data/raw_8bit/pcb_uneven_light.png` |

## 5. Docker & 로컬 실행 방법
```bash
# 로컬 직접 실행 (PYTHONPATH 불필요)
python chapters/ch03_beginner_high_digital_image_and_kernels/01_beginner.py
python chapters/ch03_beginner_high_digital_image_and_kernels/02_expert.py

# 기능별 개별 실습 스크립트 직접 실행
python chapters/ch03_beginner_high_digital_image_and_kernels/step01_luminance_and_illusion.py
python chapters/ch03_beginner_high_digital_image_and_kernels/step02_sampling_nyquist_aliasing.py
python chapters/ch03_beginner_high_digital_image_and_kernels/step03_bit_depth_quantization.py
python chapters/ch03_beginner_high_digital_image_and_kernels/step04_convolution_emboss_cartoon.py

# 테스트
pytest chapters/ch03_beginner_high_digital_image_and_kernels/test_ch00.py -v

# 파트 공통 Docker 컨테이너 (part2_dl_app)
docker exec -w /apps/learn_computervision part2_dl_app pytest chapters/ch03_beginner_high_digital_image_and_kernels/test_ch00.py -v
```

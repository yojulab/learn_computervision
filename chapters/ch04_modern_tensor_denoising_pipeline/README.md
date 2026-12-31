# ch04. 16-bit HDR 텐서 파이프라인 및 경량 영상 복원(디노이징)

## 1. 단원 학습 목표 & 아키텍처 위치

- 실제 16-bit 센서 영상(`data/raw_16bit/industrial_hdr_16bit.png`)에서 단순 스케일링 손실 vs **백분위 스케일링 + 로그/감마 톤매핑** 동적 범위 보존율을 비교합니다.
- `torchvision.transforms.v2` 스타일의 **함수형 `TensorCompose` 배치 파이프라인(`NHWC -> NCHW`)** 을 구현하고 개별 루프와 비교합니다.
- **2D Haar 웨이브릿 Soft-thresholding**과 **Non-Local Means(NLM)** 디노이징 성능을 PSNR/SSIM으로 정량 평가합니다.

| 트랙 구분 | 위치 | 대응 세션 | 핵심 기술 |
| :--- | :--- | :--- | :--- |
| **Stage B · 최신 실무** | `chapters/ch04_modern_tensor_denoising_pipeline/` | B1 · B2 | 16-bit HDR, `TensorCompose`, NCHW 정규화, Haar/NLM, PSNR/SSIM |

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    HDR["industrial_hdr_16bit.png (uint16)"] --> TM["Percentile + Log/Gamma 톤매핑"]
    TM --> DEN["Haar 웨이브릿 / NLM 디노이징"]
    DEN --> MET["PSNR / SSIM 평가"]
    PCB["pcb_uneven_light.png"] --> PIPE["TensorCompose (NHWC to NCHW)"]
    MET --> OUT["data/outputs/ch04_hdr16_denoising.png"]
```

## 3. 디렉터리 및 소스 파일 구조

```text
chapters/ch04_modern_tensor_denoising_pipeline/
├── __init__.py
├── README.md
├── 01_beginner.py                   # 16-bit HDR 스케일링 + NCHW 정규화 최소 구현
├── 02_expert.py                     # TensorCompose·Haar·NLM 디노이징 및 비교 PNG
├── step01_hdr_16bit_tonemapping.py  # [단독 실습] 16-bit HDR 백분위 클리핑 + 로그/감마 톤매핑
├── step02_tensor_compose_nchw.py    # [단독 실습] TensorCompose HWC->NCHW 단계별 통계·배치 속도
├── step03_haar_wavelet_denoising.py # [단독 실습] 2x2 직교 Haar 분해 및 Soft-Thresholding
├── step04_nlm_denoising_psnr_ssim.py# [단독 실습] NLM 패치 자기유사도 디노이징 및 PSNR/SSIM
├── lab_minimal.ipynb                # 입문/심화 결과 비교 최소 노트북 (4셀)
└── test_ch04.py                     # pytest 자동 검증
```

### 기능별 단독 실습 파일 (`step01` ~ `step04`)

| 단계 | 파일명 | 핵심 학습 내용 | 직접 실행 명령어 |
| :---: | :--- | :--- | :--- |
| `step01` | `step01_hdr_16bit_tonemapping.py` | 16-bit `uint16` HDR 로드, 단순 선형 vs 1~99% 백분위+로그/감마 톤매핑 암부 대비 비교 | `python chapters/ch04_modern_tensor_denoising_pipeline/step01_hdr_16bit_tonemapping.py` |
| `step02` | `step02_tensor_compose_nchw.py` | `TensorCompose` 함수형 파이프라인(HWC `uint8`→`[0,1]`→NCHW→Mean/Std) 통계·속도 | `python chapters/ch04_modern_tensor_denoising_pipeline/step02_tensor_compose_nchw.py` |
| `step03` | `step03_haar_wavelet_denoising.py` | 2×2 직교 Haar 분해(`LL`/`LH`/`HL`/`HH`), 고주파 Soft-Thresholding, 역변환 PSNR | `python chapters/ch04_modern_tensor_denoising_pipeline/step03_haar_wavelet_denoising.py` |
| `step04` | `step04_nlm_denoising_psnr_ssim.py` | 패치 자기유사도 가중 평균 NLM 디노이징 및 PSNR·SSIM 정량 비교 | `python chapters/ch04_modern_tensor_denoising_pipeline/step04_nlm_denoising_psnr_ssim.py` |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh --profile app up -d
./run.sh exec app python chapters/ch04_modern_tensor_denoising_pipeline/01_beginner.py
./run.sh exec app python chapters/ch04_modern_tensor_denoising_pipeline/02_expert.py
./run.sh exec app python chapters/ch04_modern_tensor_denoising_pipeline/step01_hdr_16bit_tonemapping.py
./run.sh exec app pytest chapters/ch04_modern_tensor_denoising_pipeline -v
```

### 로컬 실행 (`PYTHONPATH` 불필요)
```bash
python chapters/ch04_modern_tensor_denoising_pipeline/01_beginner.py
python chapters/ch04_modern_tensor_denoising_pipeline/02_expert.py
python chapters/ch04_modern_tensor_denoising_pipeline/step01_hdr_16bit_tonemapping.py
python chapters/ch04_modern_tensor_denoising_pipeline/step02_tensor_compose_nchw.py
python chapters/ch04_modern_tensor_denoising_pipeline/step03_haar_wavelet_denoising.py
python chapters/ch04_modern_tensor_denoising_pipeline/step04_nlm_denoising_psnr_ssim.py
pytest chapters/ch04_modern_tensor_denoising_pipeline -v
```

### AI CLI 추천 프롬프트
1. `industrial_hdr_16bit.png`의 핫픽셀(65000+)이 단순 `x / 65535` 스케일링에 어떤 악영향을 주는지 설명해줘.
2. `haar_soft_denoise_2d`와 `nlm_patch_denoise`의 PSNR·SSIM 차이와 계산 비용을 비교해줘.
3. `TensorCompose`에 RandomHorizontalFlip 변환을 추가하는 방법을 코드로 보여줘.

## 5. 핵심 체크리스트 & 실무 팁

- [ ] `hdr16_dtype == "uint16"`로 무손실 디코딩됨을 확인했는가?
- [ ] `dynamic_bins_naive_vs_toned`에서 톤매핑 후 8-bit 표현 계조가 대폭 늘어남을 확인했는가?
- [ ] Haar/NLM 디노이징 모두 `noisy_psnr` 대비 PSNR이 개선되었는가?

> **💡 실무 팁 (Production Tip):** X-ray·열화상·라인스캔 산업 영상은 극단적 반사 핫픽셀 때문에 `min/max` 대신 `1%~99%` 백분위 스케일링을 적용해야 암부 결함 신호가 사라지지 않습니다.

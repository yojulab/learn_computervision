# Docker 실행 가이드 (`learn_computervision`)

## 1. 컨테이너 빌드 및 기동

```bash
cd dockers
./run.sh --profile app up -d --build
```

## 2. 전체 테스트 및 챕터별 실행

```bash
# 전체 회귀 테스트 (6개 챕터 12개 테스트)
./run.sh exec app pytest chapters -v

# Stage A: 고전 기술 (ch01 ~ ch03)
./run.sh exec app python chapters/ch01_classic_color_filter_binarization/01_beginner.py
./run.sh exec app python chapters/ch01_classic_color_filter_binarization/02_expert.py
./run.sh exec app python chapters/ch02_classic_edge_morphology_homography/02_expert.py
./run.sh exec app python chapters/ch03_classic_augmentation_labeling_balance/02_expert.py

# Stage B: 최신 기술 (ch04 ~ ch06)
./run.sh exec app python chapters/ch04_modern_tensor_denoising_pipeline/02_expert.py
./run.sh exec app python chapters/ch05_modern_foundation_roi_deepmatch_letterbox/02_expert.py
./run.sh exec app python chapters/ch06_modern_sync_aug_validation_webdataset/02_expert.py
```

## 3. 실습 데이터 재생성 및 시각화 결과 확인

- 데이터 재생성: `./run.sh exec app python -m shared.dataset_hub`
- 비교 이미지 출력 위치: 볼륨 마운트된 호스트의 `data/outputs/ch01_*.png ~ ch06_*.png`

## 4. 종료 및 트러블슈팅

- 컨테이너 종료: `./run.sh down`
- 의존성 변경 후 재빌드: `./run.sh --profile app build --no-cache`
- `permission denied` 발생 시: `chmod +x dockers/run.sh`

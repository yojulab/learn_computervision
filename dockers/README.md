# Docker 실행 가이드 (`learn_computervision`)

## 빠른 시작

```bash
cd dockers
./run.sh --profile app up -d --build
./run.sh exec app pytest -v
```

## 개별 챕터 실행 예시

```bash
./run.sh exec app python chapters/ch01_classic_color_filter_binarization/01_beginner.py
./run.sh exec app python chapters/ch01_classic_color_filter_binarization/02_expert.py
```

## 종료 및 문제 해결

- 컨테이너 종료: `./run.sh down`
- 볼륨 포함 재빌드: `./run.sh --profile app build --no-cache`
- `permission denied` 발생 시: `chmod +x dockers/run.sh`

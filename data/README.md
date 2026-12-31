# 실습 데이터셋 안내 (`data/`)

Part 2-1 이미지 전처리 강의의 모든 챕터는 난수 메모리 배열 대신 아래 **실제 디스크 파일**을 읽어 실행됩니다.
기존 `datas/images/`의 이미지들은 표준 경로 **`data/images/`**로 이관되었습니다.

## 데이터셋 파일 명세

| 경로 | 포맷 / 스펙 | 의도된 특성 · 설명 | 사용 챕터 |
| :--- | :--- | :--- | :--- |
| `data/images/Edge_detection_betweenPixel_01.png` | PNG | 픽셀 격자 사이 경계(에지) 형성 설명 도식 | `ch00` |
| `data/images/Edge_detection_betweenPixel_02.png` | PNG | 인접 픽셀 경계 변화량 비교 도식 | `ch00` |
| `data/images/lines.png` | PNG | Hesse `(ρ, θ)` Hough Transform 직선 검출 원본 예제 | `ch02` |
| `data/raw_8bit/pcb_uneven_light.png` | `128x128` RGB 8-bit PNG | 좌우 조명 구배, 납땜 패드·IC, Gaussian + Salt & Pepper 노이즈 | `ch00`, `ch01`, `ch03`, `ch04`, `ch06` |
| `data/raw_8bit/defect_plate.png` | `128x128` RGB 8-bit PNG | 금속 배경 위 부품 다각형, 미세 대각선 스크래치, 핀홀·외부 점 노이즈 | `ch02`, `ch05` |
| `data/raw_8bit/tilted_nameplate.png` | `128x160` RGB 8-bit PNG | 원근(Homography) 기울어짐이 적용된 설비 명판 영상 | `ch02`, `ch05` |
| `data/raw_16bit/industrial_hdr_16bit.png` | `96x128` 16-bit Gray PNG (`uint16`) | 암부 저대비 구조물(`1120~9000`) + 고휘도 반사 핫픽셀(`~65145`) | `ch04` |
| `data/annotations/nameplate_corners.json` | JSON | 명판 정면/기울어짐 기준 코너 좌표 및 정답 Homography 행렬 | `ch02`, `ch05` |
| `data/annotations/voc_sample.xml` | LabelImg Pascal VOC XML | `ic_chip` 1개, `solder_pad` 4개 바운딩박스 | `ch03` |
| `data/annotations/coco_instances.json` | COCO JSON | 20장, 불균형 클래스 분포(`normal`: 14, `scratch`: 4, `crack`: 2) | `ch03`, `ch06` |
| `data/annotations/yolo_labels/*.txt` | YOLO TXT (4개) | 정상 3개 + 의도적 오류 1개(`sample_03_corrupt.txt`) | `ch06` |
| `data/annotations/auto_label_candidates.jsonl` | JSONL (24건) | 클래스 확률 + 16차원 임베딩 (근접 중복 3쌍, 이상치 2건 포함) | `ch06` |
| `data/shards/industrial_shard_000.tar` | WebDataset `.tar` | 8개 샘플(`00000X.png`, `.cls`, `.json`) 수록 스트리밍 샤드 | `ch06` |

## 재생성 명령어

```bash
python -m shared.dataset_hub
```

> 시각화 비교 결과 이미지(`ch00_foundation_kernels_grid.png` ~ `ch06_mosaic_cutmix_shard.png`)는 각 챕터 `02_expert.py` 실행 시 `data/outputs/`에 자동 저장되며 `.gitignore`로 추적에서 제외됩니다.

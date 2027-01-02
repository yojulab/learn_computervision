# Chapter 06 - L2 실습 (`L2_practice`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch06_augmentation_pipeline.md](../../../docs/ch06_augmentation_pipeline.md)

객체 검출 학습용 바운딩박스 동기화 증강과 `Raw -> Clean -> Augment` 일괄 전처리 러너를 구현합니다.

## E2E 실행 구조

```mermaid
flowchart LR
    A["batch_parts/*.png"] --> B["CLAHE + 경량 블러 정제"]
    B --> C["AlbumentationsX 증강"]
    C --> D["비교 그리드 및 JSON 리포트"]
```

## 스크립트 목록

| 파일 | 핵심 기능 | 주요 산출물 |
| :--- | :--- | :--- |
| [bbox_sync_augmentor.py](./bbox_sync_augmentor.py) | COCO BBox 동기화 및 `min_visibility=0.3` 필터링 | `output/ch06/l2_bbox_sync/bbox_sync_grid.png` |
| [e2e_preprocess_runner.py](./e2e_preprocess_runner.py) | 배치 이미지 정제·증강·휘도 변화 리포트 생성 | `output/ch06/l2_e2e_runner/e2e_report.json` |

## 실행 방법

```bash
python3 chapters/ch06_augmentation_pipeline/L2_practice/bbox_sync_augmentor.py
python3 chapters/ch06_augmentation_pipeline/L2_practice/e2e_preprocess_runner.py
```

# Chapter 06 - L3 심화 (`L3_advanced`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch06_augmentation_pipeline.md](../../../docs/ch06_augmentation_pipeline.md)

증강 파이프라인이 동일 시드에서 동일한 이미지 바이트(SHA-256 해시)와 바운딩박스를 생성하는지, 그리고 변환된 모든 박스가 이미지 경계 내에 있는지 자동 감사합니다.

## 감사 흐름

```mermaid
flowchart TD
    S["테스트 시드 집합 (42, 77, 123)"] --> R1["1차 증강 실행"]
    S --> R2["2차 증강 실행"]
    R1 --> V["SHA-256 해시 및 BBox 좌표 비교"]
    R2 --> V
    V --> O["deterministic_aug_audit.json (PASS/FAIL)"]
```

## 스크립트 목록

| 파일 | 검증 항목 | 주요 산출물 |
| :--- | :--- | :--- |
| [deterministic_aug_audit.py](./deterministic_aug_audit.py) | 시드 결정론(해시 동일성) 및 BBox 경계 유효성 감사 | `output/ch06/l3_aug_audit/deterministic_aug_audit.json` |

## 실행 방법

```bash
python3 chapters/ch06_augmentation_pipeline/L3_advanced/deterministic_aug_audit.py
```

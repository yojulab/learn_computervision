# Chapter 04. 엣지·모폴로지·윤곽선 및 비디오 스트림 처리

> 상위 허브: [chapters/README.md](../README.md) | 상세 교안: [docs/ch04_edge_contour_video.md](../../docs/ch04_edge_contour_video.md)

불균일 조명의 제조 부품 이미지(`part_lowlight.png`)에서 엣지·모폴로지·윤곽선을 검출하고, 합성 컨베이어 영상(`conveyor_3s.mp4`)에서 프레임을 샘플링·병렬 처리하는 단계별 실습 챕터입니다.

## 학습 흐름

```mermaid
flowchart LR
    A["L1_intro (기초 원리)"] --> B["L2_practice (실전 파이프라인)"]
    B --> C["L3_advanced (멀티스레드 스트림)"]
    C --> D["output/ch04 (검증 산출물)"]
```

## 단계별 구성

| 레벨 | 디렉터리 | 주요 내용 | 산출물 경로 |
| :--- | :--- | :--- | :--- |
| **L1 기초** | [L1_intro](./L1_intro/README.md) | Sobel/Scharr/Canny, 모폴로지, Contour, VideoCapture | `output/ch04/l1_*` |
| **L2 실습** | [L2_practice](./L2_practice/README.md) | 결함 ROI 자동 크롭 및 모션 기반 키프레임 샘플링 | `output/ch04/l2_*` |
| **L3 심화** | [L3_advanced](./L3_advanced/README.md) | `threading` + `queue` Producer-Consumer 비디오 리더 | `output/ch04/l3_*` |

## 상세 교안

- [ch04_edge_contour_video.md](../../docs/ch04_edge_contour_video.md)

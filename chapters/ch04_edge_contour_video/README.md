# Chapter 04. 엣지·모폴로지·윤곽선 및 비디오 스트림 처리

> 상위 허브: [chapters/README.md](../README.md) | 상세 교안: [docs/ch04_edge_contour_video.md](../../docs/ch04_edge_contour_video.md)

불균일 조명의 제조 부품 이미지(`part_lowlight.png`)에서 엣지·모폴로지·윤곽선을 검출하고, 합성 컨베이어 영상(`conveyor_3s.mp4`)에서 프레임을 샘플링·병렬 처리하는 단계별 실습 챕터입니다.

### 왜 배우는가 · 현업 적용 예시 · 이전 한계와 해결

| 기법/기능 | 사용 이유 & 업무 예시 | 이전 방식의 한계 → 해결점 | 부족한 점(주의/보완) |
| :--- | :--- | :--- | :--- |
| **Sobel / Scharr / Canny** | 금속·PCB 외곽선과 미세 균열 경계를 얇고 연속적으로 추출 | 단순 밝기 차분은 굵고 잡음 많은 경계 생성 → NMS+이중 임계값 Canny로 정밀 엣지 확보 | 저대비·반사광 영역에서 임계값에 민감하므로 사전 CLAHE/블러 필수 |
| **Morphology (Open/Close/Blackhat)** | 이진 마스크의 작은 점 노이즈 제거, 끊긴 결함 연결, 어두운 스크래치 강조 | 단순 이진화 결과는 점·구멍이 많아 바로 ROI화 불가 → 구조 요소 커널로 형태 정제 | 커널이 크거나 반복이 많으면 미세 결함이 소실될 수 있음 |
| **Contour & 결함 ROI 크롭** | 검출된 결함 후보의 위치·크기를 JSON 좌표로 구조화하고 자동 크롭 | 픽셀 마스크만으로는 다운스트림 분류/보고 불가 → 면적·원형도 필터 + `boundingRect` | 복잡한 표면 텍스처가 결함으로 오탐될 수 있어 딥러닝 판별기(`Ch.05+`)와 결합 권장 |
| **모션 샘플링 & 멀티스레드 큐** | 컨베이어 CCTV에서 정적 중복 프레임 제거 및 실시간 프레임 드롭 방지 | 단일 루프 `VideoCapture`는 I/O 대기 시 병목·라벨링 낭비 → `absdiff` 선별 & Producer-Consumer 큐 | GIL 제약·메모리 폭주 방지를 위해 `queue.Queue(maxsize)` 제한 및 Sentinel 종료 필수 |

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

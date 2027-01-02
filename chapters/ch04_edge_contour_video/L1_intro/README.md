# Chapter 04 - L1 기초 (`L1_intro`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch04_edge_contour_video.md](../../../docs/ch04_edge_contour_video.md)

엣지 검출, 모폴로지 연산, 윤곽선(Contour) 추출, OpenCV 비디오 프레임 읽기를 단일 스크립트(`# %%` 셀 단위)로 익힙니다.

> **이 단계가 필요한 이유**: `Ch.03`의 이진화 결과만으로는 끊긴 경계선·잔 잡음·비디오 연속 프레임을 다루기 어렵습니다. 엣지·모폴로지·컨투어·비디오 I/O를 각각 분리해 동작 원리를 확인합니다. (한계: 자동 결함 크롭·모션 선별은 `L2_practice`, 병렬 스트림은 `L3_advanced`에서 구현합니다.)

## 파이프라인 흐름

```mermaid
flowchart LR
    S1["01_sobel_canny_edge"] --> S2["02_morphology_ops"]
    S2 --> S3["03_contour_bbox"]
    S3 --> S4["04_video_frame_reader"]
```

## 스크립트 목록

| 파일 | 핵심 API | 사용 이유 · 한계/보완 |
| :--- | :--- | :--- |
| [01_sobel_canny_edge.py](./01_sobel_canny_edge.py) | `cv2.Sobel`, `cv2.Scharr`, `cv2.Canny` | PCB/금속 경계·균열 추출 (저대비 영역에서 임계값 민감 → 사전 CLAHE 보완) |
| [02_morphology_ops.py](./02_morphology_ops.py) | `cv2.erode`, `cv2.dilate`, `cv2.morphologyEx` | 이진 마스크 점 노이즈 제거·틈 메움 (과도한 반복 시 미세 결함 소실 주의) |
| [03_contour_bbox.py](./03_contour_bbox.py) | `cv2.findContours`, `cv2.boundingRect` | 픽셀 마스크를 결함 BBox 좌표로 변환 (복잡 배경 오탐 → 면적/원형도 필터 필요) |
| [04_video_frame_reader.py](./04_video_frame_reader.py) | `cv2.VideoCapture`, `np.linspace` | 컨베이어 영상 메타정보·키프레임 확인 (단일 루프 I/O 병목 → `L3` 멀티스레드 큐) |

## 실행 방법

```bash
python3 chapters/ch04_edge_contour_video/L1_intro/01_sobel_canny_edge.py
python3 chapters/ch04_edge_contour_video/L1_intro/02_morphology_ops.py
python3 chapters/ch04_edge_contour_video/L1_intro/03_contour_bbox.py
python3 chapters/ch04_edge_contour_video/L1_intro/04_video_frame_reader.py
```

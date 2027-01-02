# Chapter 04 - L1 기초 (`L1_intro`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch04_edge_contour_video.md](../../../docs/ch04_edge_contour_video.md)

엣지 검출, 모폴로지 연산, 윤곽선(Contour) 추출, OpenCV 비디오 프레임 읽기를 단일 스크립트(`# %%` 셀 단위)로 익힙니다.

## 파이프라인 흐름

```mermaid
flowchart LR
    S1["01_sobel_canny_edge"] --> S2["02_morphology_ops"]
    S2 --> S3["03_contour_bbox"]
    S3 --> S4["04_video_frame_reader"]
```

## 스크립트 목록

| 파일 | 핵심 API | 주요 출력 |
| :--- | :--- | :--- |
| [01_sobel_canny_edge.py](./01_sobel_canny_edge.py) | `cv2.Sobel`, `cv2.Scharr`, `cv2.Canny` | `output/ch04/l1_01_sobel_canny/edge_comparison_grid.png` |
| [02_morphology_ops.py](./02_morphology_ops.py) | `cv2.erode`, `cv2.dilate`, `cv2.morphologyEx` | `output/ch04/l1_02_morphology/morphology_grid.png` |
| [03_contour_bbox.py](./03_contour_bbox.py) | `cv2.findContours`, `cv2.boundingRect` | `output/ch04/l1_03_contour_bbox/contour_grid.png` |
| [04_video_frame_reader.py](./04_video_frame_reader.py) | `cv2.VideoCapture`, `np.linspace` | `output/ch04/l1_04_video_reader/video_keyframes_grid.png` |

## 실행 방법

```bash
python3 chapters/ch04_edge_contour_video/L1_intro/01_sobel_canny_edge.py
python3 chapters/ch04_edge_contour_video/L1_intro/02_morphology_ops.py
python3 chapters/ch04_edge_contour_video/L1_intro/03_contour_bbox.py
python3 chapters/ch04_edge_contour_video/L1_intro/04_video_frame_reader.py
```

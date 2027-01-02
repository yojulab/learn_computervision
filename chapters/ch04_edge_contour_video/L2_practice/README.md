# Chapter 04 - L2 실습 (`L2_practice`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch04_edge_contour_video.md](../../../docs/ch04_edge_contour_video.md)

기초 영상 처리 기법을 조합해 결함 후보 ROI를 자동 크롭하고, 컨베이어 영상에서 움직임이 있는 키프레임만 선별 저장합니다.

## 동작 구조

```mermaid
flowchart TD
    I["part_lowlight.png"] --> B["Blackhat + Otsu + Close"]
    B --> C["Contour 필터링 및 ROI 크롭"]
    V["conveyor_3s.mp4"] --> D["연속 프레임 absdiff"]
    D --> K["임계값 이상 키프레임 저장"]
```

## 스크립트 목록

| 파일 | 역할 | 주요 산출물 |
| :--- | :--- | :--- |
| [defect_roi_extractor.py](./defect_roi_extractor.py) | 어두운 표면 결함 ROI 자동 크롭 및 JSON 기록 | `output/ch04/l2_defect_rois/defect_rois.json` |
| [video_motion_frame_sampler.py](./video_motion_frame_sampler.py) | 프레임 차분 기반 모션 키프레임 선별 | `output/ch04/l2_motion_keyframes/motion_keyframes.json` |

## 실행 방법

```bash
python3 chapters/ch04_edge_contour_video/L2_practice/defect_roi_extractor.py
python3 chapters/ch04_edge_contour_video/L2_practice/video_motion_frame_sampler.py
```

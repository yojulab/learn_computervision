# Chapter 04 - L2 실습 (`L2_practice`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch04_edge_contour_video.md](../../../docs/ch04_edge_contour_video.md)

기초 영상 처리 기법을 조합해 결함 후보 ROI를 자동 크롭하고, 컨베이어 영상에서 움직임이 있는 키프레임만 선별 저장합니다.

> **L1 대비 이 단계가 필요한 이유**: 개별 연산 확인만으로는 실제 검사 라인의 결함 후보 수집과 CCTV 중복 프레임 절약을 달성할 수 없습니다. (한계: 실시간 고프레임 영상의 I/O 병목 해결은 `L3_advanced`, 복잡 결함 분류는 `Ch.05+` 딥러닝으로 연결됩니다.)

## 동작 구조

```mermaid
flowchart TD
    I["part_lowlight.png"] --> B["Blackhat + Otsu + Close"]
    B --> C["Contour 필터링 및 ROI 크롭"]
    V["conveyor_3s.mp4"] --> D["연속 프레임 absdiff"]
    D --> K["임계값 이상 키프레임 저장"]
```

## 스크립트 목록

| 파일 | 역할 | 사용 이유 · 한계/보완 |
| :--- | :--- | :--- |
| [defect_roi_extractor.py](./defect_roi_extractor.py) | 어두운 표면 결함 ROI 자동 크롭 및 JSON 기록 | 불균일 조명 위 스크래치 후보 자동 수집 (배경 텍스처 오탐은 분류 모델과 결합해 제거) |
| [video_motion_frame_sampler.py](./video_motion_frame_sampler.py) | 프레임 차분 기반 모션 키프레임 선별 | 정적 중복 프레임 제거로 라벨링 비용 절감 (조명 깜빡임 시 오검출 → 차분 임계값 조정) |

## 실행 방법

```bash
python3 chapters/ch04_edge_contour_video/L2_practice/defect_roi_extractor.py
python3 chapters/ch04_edge_contour_video/L2_practice/video_motion_frame_sampler.py
```

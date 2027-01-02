# Chapter 04 교안: 엣지·모폴로지·윤곽선 및 비디오 스트림 처리

## 기술 사용 이유 · 실무 업무 예시 · 한계와 보완

| 항목 | 핵심 내용 |
| :--- | :--- |
| **사용 이유 & 분야·업무 예시** | **PCB/금속 미세 결함 ROI 자동 크롭**과 **컨베이어 CCTV 중복 프레임 절감·실시간 프레임 드롭 방지**를 위해 사용합니다. |
| **이전 미해결 한계 → 해결점** | 픽셀 이진화 마스크만으로는 결함 좌표화·노이즈 점 제거·비디오 I/O 병목 해결 불가 → Canny, Open/Close/Blackhat, Contour 필터, 모션 샘플링·Producer-Consumer 큐로 해결합니다. |
| **부족한 점(한계) & 다음 연결** | 규칙 기반 엣지/모폴로지는 복잡 텍스처 오탐이 발생하며 GIL 제약이 있어, 딥러닝 학습용 라벨 규격 통합·검수가 필요합니다 → **Ch.05 데이터셋 포맷·EDA**로 이어집니다. |

## 1. 학습 목표

- Sobel/Scharr 1차 미분과 Canny 다단계 엣지 검출의 차이를 이해하고 자동 임계값을 설계한다.
- 모폴로지 연산(Erode, Dilate, Open, Close, Gradient, Blackhat)으로 이진 마스크 노이즈를 정리한다.
- 윤곽선(Contour) 면적·원형도 필터링을 통해 결함 후보 ROI를 자동으로 크롭한다.
- `cv2.VideoCapture`와 `threading` + `queue.Queue`로 비디오 스트림을 안정적으로 처리한다.

## 2. 처리 파이프라인 개요

```mermaid
flowchart LR
    A["원본 영상 (part_lowlight.png)"] --> B["GaussianBlur"]
    B --> C["Sobel / Scharr / Canny"]
    C --> D["Morphology (Open / Close / Blackhat)"]
    D --> E["findContours + BBox 필터링"]
    E --> F["ROI 크롭 및 JSON 메타데이터"]
```

## 3. 핵심 알고리즘 비교

| 기법 | 목적 | 장점 | 주의점 |
| :--- | :--- | :--- | :--- |
| **Sobel / Scharr** | 밝기 기울기 크기·방향 계산 | 연속적인 엣지 강도 확보 | 임계값 이진화 별도 필요 |
| **Canny** | 얇고 연결된 이진 엣지 추출 | 비최대 억제 + 히스테리시스 | 저대비 영역에서 임계값 민감 |
| **Open / Close** | 작은 노이즈 제거 / 틈 메우기 | 구조 요소(kernel)로 크기 제어 | 과도 반복 시 미세 결함 소실 |
| **Blackhat** | 밝은 배경 위 어두운 결함 강조 | 불균일 조명 영향 완화 | 커널 크기를 결함보다 크게 설정 |
| **Producer-Consumer** | I/O와 연산 스레드 분리 | 프레임 처리 병목 완화 | 큐 크기 제한 및 Sentinel 종료 필수 |

## 4. 실습 파일 안내

- 챕터 허브: [ch04_edge_contour_video/README.md](../chapters/ch04_edge_contour_video/README.md)
- L1 기초: [01_sobel_canny_edge.py](../chapters/ch04_edge_contour_video/L1_intro/01_sobel_canny_edge.py), [02_morphology_ops.py](../chapters/ch04_edge_contour_video/L1_intro/02_morphology_ops.py), [03_contour_bbox.py](../chapters/ch04_edge_contour_video/L1_intro/03_contour_bbox.py), [04_video_frame_reader.py](../chapters/ch04_edge_contour_video/L1_intro/04_video_frame_reader.py)
- L2 실습: [defect_roi_extractor.py](../chapters/ch04_edge_contour_video/L2_practice/defect_roi_extractor.py), [video_motion_frame_sampler.py](../chapters/ch04_edge_contour_video/L2_practice/video_motion_frame_sampler.py)
- L3 심화: [multithread_stream_reader.py](../chapters/ch04_edge_contour_video/L3_advanced/multithread_stream_reader.py)

## 5. 헤드리스 실행 체크리스트

- 모든 스크립트는 CLI 인자 없이 `python3 <경로>`로 실행되며 종료 코드 `0`을 반환합니다.
- 모든 시각화 이미지·JSON 리포트는 `output/ch04/` 아래에 저장됩니다.

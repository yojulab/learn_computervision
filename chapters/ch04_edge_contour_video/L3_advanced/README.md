# Chapter 04 - L3 심화 (`L3_advanced`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch04_edge_contour_video.md](../../../docs/ch04_edge_contour_video.md)

디스크/카메라 I/O 대기를 줄이기 위해 `threading`과 제한된 크기의 `queue.Queue`로 Producer-Consumer 파이프라인을 구성합니다.

> **L2 대비 이 단계가 필요한 이유**: `L2`의 단일 루프 비디오 처리는 읽기(I/O)와 연산(Canny 등)이 직렬 대기해 실시간 스트림에서 프레임 드롭이 발생합니다. 스레드 분리를 통해 병목을 완화합니다. (한계: Python GIL로 인한 CPU 바운드 확장 한계 → 운영 환경에선 멀티프로세싱/GStreamer/TensorRT 파이프라인 검토 필요.)

## 아키텍처

```mermaid
flowchart LR
    P["Producer 스레드 (VideoCapture)"] --> Q["Bounded Queue (maxsize=8)"]
    Q --> C["Consumer 스레드 (Canny 분석)"]
    C --> R["stream_report.json 및 미리보기 그리드"]
```

## 스크립트 목록

| 파일 | 핵심 패턴 | 사용 이유 · 한계/보완 |
| :--- | :--- | :--- |
| [multithread_stream_reader.py](./multithread_stream_reader.py) | Producer-Consumer, Sentinel 종료, 백프레셔 계측 | 실시간 CCTV·컨베이어 지연/드롭 방지 (`maxsize` 제한으로 메모리 폭주 차단, 예외 재연결은 운영 보강 필요) |

## 실행 방법

```bash
python3 chapters/ch04_edge_contour_video/L3_advanced/multithread_stream_reader.py
```

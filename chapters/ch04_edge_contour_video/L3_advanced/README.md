# Chapter 04 - L3 심화 (`L3_advanced`)

> 상위 챕터: [../README.md](../README.md) | 상세 교안: [../../../docs/ch04_edge_contour_video.md](../../../docs/ch04_edge_contour_video.md)

디스크/카메라 I/O 대기를 줄이기 위해 `threading`과 제한된 크기의 `queue.Queue`로 Producer-Consumer 파이프라인을 구성합니다.

## 아키텍처

```mermaid
flowchart LR
    P["Producer 스레드 (VideoCapture)"] --> Q["Bounded Queue (maxsize=8)"]
    Q --> C["Consumer 스레드 (Canny 분석)"]
    C --> R["stream_report.json 및 미리보기 그리드"]
```

## 스크립트 목록

| 파일 | 핵심 패턴 | 주요 산출물 |
| :--- | :--- | :--- |
| [multithread_stream_reader.py](./multithread_stream_reader.py) | Producer-Consumer, Sentinel 종료, 백프레셔 계측 | `output/ch04/l3_multithread_reader/stream_report.json` |

## 실행 방법

```bash
python3 chapters/ch04_edge_contour_video/L3_advanced/multithread_stream_reader.py
```

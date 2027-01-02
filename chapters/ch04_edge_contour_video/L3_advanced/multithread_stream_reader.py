"""L3 심화: threading + queue 기반 Producer-Consumer 멀티스레드 비디오 리더."""

from __future__ import annotations

import json
import queue
import sys
import threading
import time
from pathlib import Path

import cv2
import numpy as np

# 스크립트 기준 3단계 상위(저장소 루트)를 sys.path에 추가해 shared 모듈을 임포트합니다.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples  # noqa: E402
from shared.viz_utils import save_comparison_grid  # noqa: E402

# Producer가 Consumer에게 스트림 종료를 안전하게 알리기 위한 고유 센티널 객체입니다.
_SENTINEL: object = object()


def run_producer_consumer_reader(video_path: Path, max_queue_size: int = 8) -> dict[str, object]:
    """I/O 스레드(Producer)와 전처리 스레드(Consumer)를 분리해 비디오를 처리합니다."""
    # maxsize를 제한해 Consumer가 느려도 메모리가 무한정 커지지 않게 백프레셔를 겁니다.
    frame_queue: queue.Queue[object] = queue.Queue(maxsize=max_queue_size)
    stats = {
        "produced": 0,
        "consumed": 0,
        "dropped_backpressure": 0,
        "edge_ratios": [],
        "errors": [],
    }
    preview_edges: list[np.ndarray] = []
    preview_titles: list[str] = []
    stop_event = threading.Event()

    def producer() -> None:
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            stats["errors"].append(f"VideoCapture 열기 실패: {video_path}")  # type: ignore[union-attr]
            frame_queue.put(_SENTINEL)
            return
        try:
            idx = 0
            while not stop_event.is_set():
                ret, frame = cap.read()
                if not ret:
                    break
                try:
                    frame_queue.put((idx, frame), timeout=0.5)
                    stats["produced"] = int(stats["produced"]) + 1  # type: ignore[arg-type]
                except queue.Full:
                    dropped = int(stats["dropped_backpressure"]) + 1  # type: ignore[arg-type]
                    stats["dropped_backpressure"] = dropped
                idx += 1
        finally:
            cap.release()
            frame_queue.put(_SENTINEL)

    def consumer() -> None:
        while True:
            item = frame_queue.get()
            if item is _SENTINEL:
                frame_queue.task_done()
                break
            idx, frame = item  # type: ignore[misc]
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            ratio = float(np.count_nonzero(edges)) / edges.size
            stats["edge_ratios"].append(round(ratio, 4))  # type: ignore[union-attr]
            stats["consumed"] = int(stats["consumed"]) + 1  # type: ignore[arg-type]
            if idx % 10 == 0 and len(preview_edges) < 6:
                preview_edges.append(edges)
                preview_titles.append(f"F{idx:02d} ({ratio:.2%})")
            frame_queue.task_done()

    t0 = time.perf_counter()
    prod_t = threading.Thread(target=producer, name="video-producer")
    cons_t = threading.Thread(target=consumer, name="edge-consumer")
    prod_t.start()
    cons_t.start()
    prod_t.join(timeout=30.0)
    cons_t.join(timeout=30.0)
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    if stats["errors"]:
        raise RuntimeError("; ".join(stats["errors"]))  # type: ignore[arg-type]

    ratios: list[float] = stats.pop("edge_ratios")  # type: ignore[assignment]
    mean_edge = round(float(np.mean(ratios)), 4) if ratios else 0.0
    consumed = int(stats["consumed"])  # type: ignore[arg-type]
    fps_proc = round(consumed / max(elapsed_ms / 1000.0, 1e-6), 2)

    out_dir = OUTPUT_DIR / "ch04" / "l3_multithread_reader"
    out_dir.mkdir(parents=True, exist_ok=True)
    if preview_edges:
        save_comparison_grid(
            images=preview_edges,
            titles=preview_titles,
            out_path=out_dir / "stream_edge_preview.png",
            suptitle="Ch04 L3: Multithreaded Producer-Consumer Edge Stream",
            cols=3,
        )

    report = {
        "video": video_path.name,
        "max_queue_size": max_queue_size,
        "produced_frames": int(stats["produced"]),  # type: ignore[arg-type]
        "consumed_frames": consumed,
        "dropped_backpressure": int(stats["dropped_backpressure"]),  # type: ignore[arg-type]
        "mean_edge_ratio": mean_edge,
        "elapsed_ms": elapsed_ms,
        "throughput_fps": fps_proc,
    }
    report_path = out_dir / "stream_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    samples_dir = ensure_samples()
    video_path = samples_dir / "conveyor_3s.mp4"
    report = run_producer_consumer_reader(video_path)
    print(f"[mt_reader] {json.dumps(report)}")


if __name__ == "__main__":
    main()

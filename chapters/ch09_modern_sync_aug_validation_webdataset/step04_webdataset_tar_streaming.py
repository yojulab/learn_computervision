"""ch06 Step 04: WebDataset .tar 샤드 인메모리 스트리밍 및 NCHW 미니배치 로더.

[기능 목적]
수백만 장의 소형 이미지를 파일시스템에 풀어두면 inode 고갈과 랜덤 I/O 병목이 발생합니다.
`data/shards/industrial_shard_000.tar` 샤드 파일을 디스크에 풀지 않고
`tarfile`과 `io.BytesIO`로 `.png` · `.cls` · `.json` 멤버를 인메모리 스트리밍하여
학습에 즉시 투입 가능한 `(B, C, H, W) float32` NCHW 미니배치로 조립합니다.

[핵심 수식/원리]
1. WebDataset 샤드 명명 규칙:
   `{key}.png`, `{key}.cls`, `{key}.json` 이 동일한 접두사 `{key}`(예: `000000`)로 묶임.
2. 순차 I/O(Sequential Read) 스트리밍:
   디스크 압축 해제 없이 바이트 스트림 -> PIL 디코딩 -> `[0, 1] float32` -> `CHW` 전치 -> 미니배치 `stack`.

[01_beginner.py / 02_expert.py 와의 연결점]
- `01_beginner.py`의 `.tar` 샘플 개수 순차 카운팅을 확장하여,
- `02_expert.py`의 `stream_webdataset_batches()` 제너레이터로 미니배치·라벨·메타데이터를 함께 스트리밍합니다.
"""

from __future__ import annotations

import io
import json
import sys
import tarfile
from pathlib import Path
from typing import Iterator

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import ensure_lecture_dataset
from shared.env_config import measure_latency, print_report, seed_everything


def stream_webdataset_batches(
    shard_path: Path,
    batch_size: int = 4,
) -> Iterator[tuple[np.ndarray, list[int], list[dict]]]:
    """디스크 해제 없이 .tar 샤드에서 (NCHW 배치, 클래스 ID 리스트, JSON 메타 리스트)를 스트리밍합니다."""
    # [1단계] tar 아카이브를 순차 스캔하며 동일 키(예: 000000)의 png/cls/json 바이트를 인메모리 그룹화
    grouped: dict[str, dict[str, bytes]] = {}
    with tarfile.open(shard_path, "r") as tf:
        for member in tf:
            if not member.isfile():
                continue
            key, ext = member.name.rsplit(".", 1)
            fobj = tf.extractfile(member)
            if fobj is None:
                continue
            grouped.setdefault(key, {})[ext] = fobj.read()

    # [2단계] 정렬된 키 순서대로 PNG를 디코딩해 CHW float32 텐서로 변환하고 batch_size 단위로 yield
    imgs: list[np.ndarray] = []
    labels: list[int] = []
    metas: list[dict] = []

    for key in sorted(grouped):
        item = grouped[key]
        arr = np.asarray(Image.open(io.BytesIO(item["png"])).convert("RGB"), dtype=np.float32) / 255.0
        imgs.append(arr.transpose(2, 0, 1))
        labels.append(int(item["cls"].decode("utf-8").strip()))
        metas.append(json.loads(item["json"].decode("utf-8")))

        if len(imgs) == batch_size:
            yield np.stack(imgs, axis=0), labels, metas
            imgs, labels, metas = [], [], []

    if imgs:
        yield np.stack(imgs, axis=0), labels, metas


def run_step(batch_size: int = 4) -> dict:
    """industrial_shard_000.tar 스트리밍 배치 shape, 라벨, 메타데이터 요약 반환."""
    seed_everything(42)
    ensure_lecture_dataset()
    shard_path = _REPO_ROOT / "data/shards/industrial_shard_000.tar"

    with measure_latency() as timer:
        # [1단계] 인메모리 스트리밍 제너레이터 소비
        batches = list(stream_webdataset_batches(shard_path, batch_size=batch_size))
        total_samples = sum(len(b[1]) for b in batches)
        batch_shapes = [list(b[0].shape) for b in batches]
        labels_per_batch = [b[1] for b in batches]
        first_meta = batches[0][2][0] if batches and batches[0][2] else {}

    # [2단계] 스트리밍된 NCHW 미니배치 샘플 이미지 및 라벨 분포 패널 시각화 저장
    panels: list[dict] = []
    sample_idx = 0
    for b_imgs, b_lbls, _ in batches:
        for i in range(len(b_lbls)):
            if sample_idx >= 4:
                break
            panels.append(
                {
                    "title": f"Sample {sample_idx} (cls={b_lbls[i]})",
                    "image": b_imgs[i].transpose(1, 2, 0),
                }
            )
            sample_idx += 1
        if sample_idx >= 4:
            break
    all_labels = [lbl for b in batches for lbl in b[1]]
    panels.append(
        {
            "title": f"Streamed Labels ({total_samples} samples)",
            "x": [f"S{i}" for i in range(len(all_labels))],
            "y": all_labels,
            "kind": "bar",
        }
    )
    out_path = plot_and_show_panels(
        panels,
        out_name="ch09_step04_webdataset_streaming.png",
        suptitle="ch09 Step 04: WebDataset .tar In-Memory Streamed NCHW Samples",
    )

    return {
        "step": "step04",
        "feature": "webdataset_tar_streaming",
        "shard_file": str(shard_path.relative_to(_REPO_ROOT)),
        "total_samples": total_samples,
        "batch_size": batch_size,
        "batch_count": len(batches),
        "batch_shapes_nchw": batch_shapes,
        "labels_per_batch": labels_per_batch,
        "sample_dtype": str(batches[0][0].dtype) if batches else "none",
        "sample_value_range": [
            round(float(batches[0][0].min()), 4),
            round(float(batches[0][0].max()), 4),
        ]
        if batches
        else [],
        "first_sample_metadata": first_meta,
        "latency_ms": round(timer.elapsed_ms, 3),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch06 Step 04: WebDataset .tar Streaming", run_step())

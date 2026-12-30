"""ch06 Beginner: Sync flip/MixUp, basic YOLO label check & WebDataset shard read."""

from __future__ import annotations

import io
import json
import sys
import tarfile
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image

from shared.dataset_hub import ensure_lecture_dataset, load_rgb_image
from shared.env_config import print_report, seed_everything


def sync_horizontal_flip(img: np.ndarray, box_xyxy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    w = img.shape[1]
    flipped = img[:, ::-1, :]
    x1, y1, x2, y2 = box_xyxy
    return flipped, np.array([w - x2, y1, w - x1, y2], dtype=np.float32)


def run_beginner() -> dict:
    seed_everything(42)
    ensure_lecture_dataset()
    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    box = np.array([42.0, 42.0, 86.0, 86.0], dtype=np.float32)
    flipped_img, flipped_box = sync_horizontal_flip(pcb, box)

    # Check YOLO label line ranges in sample_00.txt vs sample_03_corrupt.txt
    yolo_dir = _REPO_ROOT / "data/annotations/yolo_labels"
    invalid_lines = 0
    for txt in sorted(yolo_dir.glob("*.txt")):
        for line in txt.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) != 5:
                invalid_lines += 1
                continue
            cls_id = int(parts[0])
            cx, cy, w, h = map(float, parts[1:])
            if cls_id not in {0, 1, 2} or not (0 <= cx <= 1 and 0 <= cy <= 1 and 0 < w <= 1 and 0 < h <= 1):
                invalid_lines += 1

    # Read samples sequentially from WebDataset .tar shard
    shard_path = _REPO_ROOT / "data/shards/industrial_shard_000.tar"
    shard_samples = 0
    with tarfile.open(shard_path, "r") as tf:
        for member in tf.getmembers():
            if member.name.endswith(".png"):
                fobj = tf.extractfile(member)
                assert fobj is not None
                _ = Image.open(io.BytesIO(fobj.read())).size
                shard_samples += 1

    return {
        "mode": "beginner",
        "flipped_shape": list(flipped_img.shape),
        "flipped_box_xyxy": [round(float(v), 1) for v in flipped_box],
        "yolo_invalid_lines_found": invalid_lines,
        "webdataset_shard_samples": shard_samples,
    }


if __name__ == "__main__":
    print_report("ch06 Beginner", run_beginner())

"""ch03 Beginner: Classic flip/rotate/crop/jitter/noise and VOC XML ROI cropping."""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np

from shared.dataset_hub import ensure_lecture_dataset, load_rgb_image
from shared.env_config import print_report, seed_everything


def parse_voc_xml(xml_path: Path) -> list[dict]:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    objs = []
    for obj in root.findall("object"):
        name = obj.findtext("name", default="unknown")
        box = obj.find("bndbox")
        assert box is not None
        x1 = int(box.findtext("xmin", "0"))
        y1 = int(box.findtext("ymin", "0"))
        x2 = int(box.findtext("xmax", "0"))
        y2 = int(box.findtext("ymax", "0"))
        objs.append({"name": name, "bbox_xyxy": [x1, y1, x2, y2]})
    return objs


def run_beginner() -> dict:
    seed_everything(42)
    ensure_lecture_dataset()
    rng = np.random.default_rng(42)
    rgb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")

    flipped = rgb[:, ::-1, :]
    rotated = np.rot90(rgb, k=1)
    h, w, _ = rgb.shape
    cropped = rgb[h // 4 : (3 * h) // 4, w // 4 : (3 * w) // 4]
    jitter = np.clip(rgb.astype(np.float32) * 1.15 + 10.0, 0, 255).astype(np.uint8)
    noisy = np.clip(rgb.astype(np.float32) + rng.normal(0.0, 8.0, rgb.shape), 0, 255).astype(np.uint8)

    voc_objs = parse_voc_xml(_REPO_ROOT / "data/annotations/voc_sample.xml")
    crops = []
    for item in voc_objs:
        x1, y1, x2, y2 = item["bbox_xyxy"]
        crops.append(rgb[y1:y2, x1:x2].shape)

    return {
        "mode": "beginner",
        "flipped_shape": list(flipped.shape),
        "rotated_shape": list(rotated.shape),
        "cropped_shape": list(cropped.shape),
        "jitter_mean_delta": round(float(jitter.mean() - rgb.mean()), 3),
        "noisy_std": round(float(noisy.std()), 3),
        "voc_object_count": len(voc_objs),
        "roi_crop_shapes": [list(s) for s in crops],
    }


if __name__ == "__main__":
    print_report("ch03 Beginner", run_beginner())

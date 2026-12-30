"""ch03 Expert: Classic aug pipeline, VOC XML ROI clipping, imbalance analysis & resampling."""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from pydantic import BaseModel, Field
from scipy.ndimage import gaussian_filter, rotate

from shared.cv_backend import backend_name, save_comparison_grid
from shared.dataset_hub import ensure_lecture_dataset, load_json, load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


class ClassicAugConfig(BaseModel):
    seed: int = 42
    rotate_deg: float = Field(default=15.0, ge=-45.0, le=45.0)
    brightness_scale: float = Field(default=1.18, gt=0.5, lt=2.0)
    contrast_scale: float = Field(default=1.12, gt=0.5, lt=2.0)
    salt_pepper_prob: float = Field(default=0.02, ge=0.0, lt=0.2)
    blur_sigma: float = Field(default=1.1, gt=0.0)


def apply_classic_augmentations(img: np.ndarray, cfg: ClassicAugConfig, rng: np.random.Generator) -> dict[str, np.ndarray]:
    f = img.astype(np.float32)
    flip_h = img[:, ::-1, :]
    rot = np.clip(rotate(f, angle=cfg.rotate_deg, reshape=False, order=1, mode="nearest"), 0, 255).astype(np.uint8)
    mean = f.mean(axis=(0, 1), keepdims=True)
    jitter = np.clip((f - mean) * cfg.contrast_scale + mean * cfg.brightness_scale, 0, 255).astype(np.uint8)
    blur = np.clip(np.stack([gaussian_filter(f[..., c], sigma=cfg.blur_sigma) for c in range(3)], axis=-1), 0, 255).astype(np.uint8)

    sp = f.copy()
    mask = rng.random(f.shape[:2])
    sp[mask < cfg.salt_pepper_prob * 0.5] = 0.0
    sp[mask > 1.0 - cfg.salt_pepper_prob * 0.5] = 255.0
    return {"flip_h": flip_h, "rotate": rot, "color_jitter": jitter, "blur": blur, "salt_pepper": sp.astype(np.uint8)}


def parse_voc_and_crop_rois(xml_path: Path, img: np.ndarray) -> list[dict]:
    """Parse LabelImg Pascal VOC XML, clip boxes safely, and extract ROI crops."""
    h, w = img.shape[:2]
    root = ET.parse(xml_path).getroot()
    rois = []
    for obj in root.findall("object"):
        name = obj.findtext("name", "unknown")
        box = obj.find("bndbox")
        if box is None:
            continue
        x1 = int(np.clip(int(box.findtext("xmin", "0")), 0, w - 1))
        y1 = int(np.clip(int(box.findtext("ymin", "0")), 0, h - 1))
        x2 = int(np.clip(int(box.findtext("xmax", "0")), x1 + 1, w))
        y2 = int(np.clip(int(box.findtext("ymax", "0")), y1 + 1, h))
        patch = img[y1:y2, x1:x2]
        rois.append({"name": name, "bbox_xyxy": [x1, y1, x2, y2], "patch": patch, "area": int((x2 - x1) * (y2 - y1))})
    return rois


def analyze_and_resample_coco(coco: dict, seed: int = 42) -> dict:
    """Measure class imbalance on COCO JSON and compute over/under-sampled distributions & weights."""
    id_to_name = {c["id"]: c["name"] for c in coco["categories"]}
    counts = Counter(id_to_name[ann["category_id"]] for ann in coco["annotations"])
    total = sum(counts.values())
    probs = np.array([c / total for c in counts.values()], dtype=np.float64)
    entropy = float(-np.sum(probs * np.log2(np.clip(probs, 1e-12, 1.0))))
    imbalance_ratio = float(max(counts.values()) / max(min(counts.values()), 1))

    # Inverse frequency class weights (mean normalized to 1.0)
    raw_w = {k: total / (len(counts) * v) for k, v in counts.items()}
    mean_w = float(np.mean(list(raw_w.values())))
    class_weights = {k: round(v / mean_w, 4) for k, v in sorted(raw_w.items())}

    # Oversampling minority classes to match majority count
    rng = np.random.default_rng(seed)
    by_class: dict[str, list[int]] = {name: [] for name in sorted(counts)}
    for ann in coco["annotations"]:
        by_class[id_to_name[ann["category_id"]]].append(ann["id"])

    target_max = max(counts.values())
    oversampled = {k: len(v) + len(rng.choice(v, size=target_max - len(v), replace=True)) for k, v in by_class.items()}

    # Undersampling majority classes to match minority count
    target_min = min(counts.values())
    undersampled = {k: len(rng.choice(v, size=target_min, replace=False)) for k, v in by_class.items()}

    return {
        "raw_counts": dict(sorted(counts.items())),
        "imbalance_ratio": round(imbalance_ratio, 3),
        "shannon_entropy_bits": round(entropy, 4),
        "class_weights": class_weights,
        "oversampled_counts": oversampled,
        "undersampled_counts": undersampled,
    }


def run_expert(config: ClassicAugConfig | None = None) -> dict:
    cfg = config or ClassicAugConfig()
    seed_everything(cfg.seed)
    ensure_lecture_dataset()
    rng = np.random.default_rng(cfg.seed)
    with measure_latency() as timer:
        rgb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
        augs = apply_classic_augmentations(rgb, cfg, rng)
        rois = parse_voc_and_crop_rois(_REPO_ROOT / "data/annotations/voc_sample.xml", rgb)
        coco = load_json("data/annotations/coco_instances.json")
        balance = analyze_and_resample_coco(coco, seed=cfg.seed)

        first_roi = rois[0]["patch"] if rois else rgb
        out_path = save_comparison_grid(
            [rgb, augs["flip_h"], augs["rotate"], augs["color_jitter"], augs["salt_pepper"], first_roi],
            ["Input PCB", "Flip H", f"Rotate {cfg.rotate_deg:.0f}", "ColorJitter", "S&P Noise", "VOC ROI Crop"],
            "ch03_classic_aug_roi.png",
        )

    return {
        "mode": "expert",
        "backend": backend_name(),
        "aug_variants": sorted(augs.keys()),
        "voc_roi_summary": [{"name": r["name"], "area": r["area"]} for r in rois],
        "class_balance": balance,
        "saved_preview": str(out_path.relative_to(_REPO_ROOT)),
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch03 Expert", run_expert())

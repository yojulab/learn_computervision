"""ch06 Expert: Mosaic/CutMix/MixUp sync, COCO/YOLO validator, triage/dedup & WebDataset stream."""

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
from pydantic import BaseModel, Field

from shared.cv_backend import backend_name, save_comparison_grid
from shared.dataset_hub import ensure_lecture_dataset, load_json, load_jsonl, load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


class ModernDataConfig(BaseModel):
    seed: int = 42
    tile_size: int = Field(default=64, ge=32, le=256)
    conf_high: float = Field(default=0.85, gt=0.0, lt=1.0)
    entropy_max: float = Field(default=0.65, gt=0.0)
    dup_cos_thresh: float = Field(default=0.98, gt=0.5, le=1.0)
    outlier_z_thresh: float = Field(default=2.0, gt=0.5)
    shard_batch_size: int = Field(default=4, ge=1, le=16)


def mosaic_4_panel(
    images: list[np.ndarray], boxes_list: list[np.ndarray], masks_list: list[np.ndarray]
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    h, w, c = images[0].shape
    canvas = np.zeros((2 * h, 2 * w, c), dtype=np.uint8)
    mask_canvas = np.zeros((2 * h, 2 * w), dtype=np.uint8)
    offsets = [(0, 0), (w, 0), (0, h), (w, h)]
    all_boxes = []
    for img, boxes, msk, (ox, oy) in zip(images[:4], boxes_list[:4], masks_list[:4], offsets):
        canvas[oy : oy + h, ox : ox + w] = img
        mask_canvas[oy : oy + h, ox : ox + w] = msk
        shifted = boxes.astype(np.float32) + np.array([ox, oy, ox, oy], dtype=np.float32)
        shifted[:, [0, 2]] = np.clip(shifted[:, [0, 2]], 0, 2 * w)
        shifted[:, [1, 3]] = np.clip(shifted[:, [1, 3]], 0, 2 * h)
        all_boxes.append(shifted)
    return canvas, np.vstack(all_boxes), mask_canvas


def cutmix_pair(
    img_a: np.ndarray, img_b: np.ndarray, y_a: np.ndarray, y_b: np.ndarray, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray, float]:
    h, w, _ = img_a.shape
    lam = float(rng.beta(1.0, 1.0))
    rat = np.sqrt(1.0 - lam)
    cw, ch = max(2, int(w * rat)), max(2, int(h * rat))
    cx, cy = int(rng.integers(0, w)), int(rng.integers(0, h))
    x1, x2 = max(cx - cw // 2, 0), min(cx + cw // 2, w)
    y1, y2 = max(cy - ch // 2, 0), min(cy + ch // 2, h)
    out = img_a.copy()
    out[y1:y2, x1:x2] = img_b[y1:y2, x1:x2]
    lam_adj = 1.0 - ((x2 - x1) * (y2 - y1) / float(h * w))
    return out, lam_adj * y_a + (1.0 - lam_adj) * y_b, float(lam_adj)


def validate_coco_and_yolo(coco: dict, yolo_dir: Path, valid_classes: set[int]) -> dict:
    cat_ids = {c["id"] for c in coco["categories"]}
    img_dims = {im["id"]: (im["width"], im["height"]) for im in coco["images"]}
    coco_errors = []
    for ann in coco["annotations"]:
        if ann["category_id"] not in cat_ids:
            coco_errors.append(f"ann {ann['id']}: invalid category_id")
        w, h = img_dims[ann["image_id"]]
        bx, by, bw, bh = ann["bbox"]
        if bw <= 0 or bh <= 0 or bx < 0 or by < 0 or bx + bw > w or by + bh > h:
            coco_errors.append(f"ann {ann['id']}: out-of-bounds bbox")

    yolo_errors = []
    valid_files = 0
    for txt in sorted(yolo_dir.glob("*.txt")):
        file_ok = True
        for lineno, line in enumerate(txt.read_text(encoding="utf-8").splitlines(), start=1):
            parts = line.strip().split()
            if len(parts) != 5:
                yolo_errors.append(f"{txt.name}:{lineno} bad field count")
                file_ok = False
                continue
            cls_id = int(parts[0])
            cx, cy, bw, bh = map(float, parts[1:])
            if cls_id not in valid_classes:
                yolo_errors.append(f"{txt.name}:{lineno} undefined class {cls_id}")
                file_ok = False
            if not (0.0 <= cx <= 1.0 and 0.0 <= cy <= 1.0):
                yolo_errors.append(f"{txt.name}:{lineno} center out of [0,1]")
                file_ok = False
            if not (0.0 < bw <= 1.0 and 0.0 < bh <= 1.0):
                yolo_errors.append(f"{txt.name}:{lineno} invalid size ({bw}, {bh})")
                file_ok = False
        if file_ok:
            valid_files += 1

    return {
        "coco_error_count": len(coco_errors),
        "yolo_valid_files": valid_files,
        "yolo_error_count": len(yolo_errors),
        "yolo_sample_errors": yolo_errors[:5],
    }


def triage_and_clean_jsonl(
    rows: list[dict], conf_high: float, entropy_max: float, dup_thresh: float, outlier_z: float
) -> dict:
    probs = np.asarray([r["probs"] for r in rows], dtype=np.float32)
    embs = np.asarray([r["embedding"] for r in rows], dtype=np.float32)

    p = np.clip(probs, 1e-8, 1.0)
    ent = -np.sum(p * np.log(p), axis=1)
    max_p = np.max(p, axis=1)
    auto = (max_p >= conf_high) & (ent <= entropy_max)
    discard = max_p < 0.40
    review = ~(auto | discard)

    norms = np.linalg.norm(embs, axis=1, keepdims=True)
    unit = embs / np.maximum(norms, 1e-8)
    sim = unit @ unit.T
    np.fill_diagonal(sim, -1.0)

    n = len(rows)
    keep = np.ones(n, dtype=bool)
    dup_ids: list[str] = []
    for i in range(n):
        if not keep[i]:
            continue
        for j in range(i + 1, n):
            if keep[j] and sim[i, j] >= dup_thresh:
                keep[j] = False
                dup_ids.append(rows[j]["sample_id"])

    kept_idx = np.where(keep)[0]
    centroid = unit[kept_idx].mean(axis=0)
    dists = np.linalg.norm(unit[kept_idx] - centroid, axis=1)
    z = (dists - dists.mean()) / max(float(dists.std()), 1e-8)
    out_ids = [rows[int(kept_idx[k])]["sample_id"] for k in range(len(kept_idx)) if z[k] > outlier_z]

    return {
        "total_candidates": n,
        "triage": {
            "auto_accept": int(auto.sum()),
            "human_review": int(review.sum()),
            "low_conf_discard": int(discard.sum()),
        },
        "dedup_removed": len(dup_ids),
        "outliers_removed": len(out_ids),
        "clean_remaining": int(len(kept_idx) - len(out_ids)),
    }


def stream_webdataset_batches(shard_path: Path, batch_size: int) -> Iterator[tuple[np.ndarray, list[int]]]:
    """Stream PNG+CLS pairs from a .tar shard into NCHW float32 mini-batches without full extraction."""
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
            if {"png", "cls", "json"}.issubset(grouped[key].keys()):
                pass

    imgs, labels = [], []
    for key in sorted(grouped):
        item = grouped[key]
        arr = np.asarray(Image.open(io.BytesIO(item["png"])).convert("RGB"), dtype=np.float32) / 255.0
        imgs.append(arr.transpose(2, 0, 1))
        labels.append(int(item["cls"].decode("utf-8").strip()))
        if len(imgs) == batch_size:
            yield np.stack(imgs, axis=0), labels
            imgs, labels = [], []
    if imgs:
        yield np.stack(imgs, axis=0), labels


def run_expert(config: ModernDataConfig | None = None) -> dict:
    cfg = config or ModernDataConfig()
    seed_everything(cfg.seed)
    ensure_lecture_dataset()
    rng = np.random.default_rng(cfg.seed)

    with measure_latency() as timer:
        pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
        plate = load_rgb_image("data/raw_8bit/defect_plate.png")
        t = cfg.tile_size
        pcb_t = np.asarray(Image.fromarray(pcb).resize((t, t), Image.Resampling.BILINEAR))
        plate_t = np.asarray(Image.fromarray(plate).resize((t, t), Image.Resampling.BILINEAR))

        imgs = [pcb_t, plate_t, pcb_t[:, ::-1, :], plate_t[::-1, :, :]]
        boxes = [np.array([[10, 10, t // 2, t // 2]], dtype=np.float32) for _ in range(4)]
        masks = [np.zeros((t, t), dtype=np.uint8) for _ in range(4)]
        for m in masks:
            m[10 : t // 2, 10 : t // 2] = 1

        mosaic, mosaic_boxes, mosaic_mask = mosaic_4_panel(imgs, boxes, masks)
        ya = np.array([1.0, 0.0, 0.0], dtype=np.float32)
        yb = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        mixup_img = np.clip(0.65 * pcb_t.astype(np.float32) + 0.35 * plate_t.astype(np.float32), 0, 255).astype(np.uint8)
        cut_img, cut_y, lam_adj = cutmix_pair(pcb_t, plate_t, ya, yb, rng)

        coco = load_json("data/annotations/coco_instances.json")
        validation = validate_coco_and_yolo(coco, _REPO_ROOT / "data/annotations/yolo_labels", {0, 1, 2})

        candidates = load_jsonl("data/annotations/auto_label_candidates.jsonl")
        datacentric = triage_and_clean_jsonl(
            candidates, cfg.conf_high, cfg.entropy_max, cfg.dup_cos_thresh, cfg.outlier_z_thresh
        )

        batches = list(stream_webdataset_batches(_REPO_ROOT / "data/shards/industrial_shard_000.tar", cfg.shard_batch_size))
        sample_hwc = (batches[0][0][0].transpose(1, 2, 0) * 255.0).astype(np.uint8)

        out_path = save_comparison_grid(
            [mosaic, mosaic_mask, mixup_img, cut_img, sample_hwc],
            ["2x2 Mosaic", "Sync Mask", "MixUp 0.65", f"CutMix lam={lam_adj:.2f}", "WebDataset #0"],
            "ch06_mosaic_cutmix_shard.png",
        )

    return {
        "mode": "expert",
        "backend": backend_name(),
        "mosaic_shape": list(mosaic.shape),
        "mosaic_box_count": int(len(mosaic_boxes)),
        "mosaic_mask_pixels": int(mosaic_mask.sum()),
        "cutmix_lam_adj": round(lam_adj, 4),
        "cutmix_label_sum": round(float(cut_y.sum()), 4),
        "label_validation": validation,
        "datacentric_cleaning": datacentric,
        "webdataset_batches": [list(b[0].shape) for b in batches],
        "saved_preview": str(out_path.relative_to(_REPO_ROOT)),
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch06 Expert", run_expert())

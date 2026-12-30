"""ch04 Expert: Mosaic/MixUp/CutMix sync engine, entropy triage, and cosine dedup/outlier cleaner."""

from __future__ import annotations

import numpy as np
from pydantic import BaseModel, Field

from shared.env_config import measure_latency, print_report, seed_everything


class DataCentricConfig(BaseModel):
    seed: int = 42
    tile_size: int = Field(default=32, ge=16, le=128)
    mixup_alpha: float = Field(default=0.4, gt=0.0)
    conf_high: float = Field(default=0.85, gt=0.0, lt=1.0)
    entropy_max: float = Field(default=0.65, gt=0.0)
    dup_cos_thresh: float = Field(default=0.98, gt=0.5, le=1.0)
    outlier_z_thresh: float = Field(default=2.0, gt=0.5)


def mosaic_4_panel(
    images: list[np.ndarray], boxes_list: list[np.ndarray], masks_list: list[np.ndarray]
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Assemble 4 images, bounding boxes [x1,y1,x2,y2], and masks into a 2x2 mosaic."""
    h, w, c = images[0].shape
    canvas = np.zeros((2 * h, 2 * w, c), dtype=np.float32)
    mask_canvas = np.zeros((2 * h, 2 * w), dtype=np.uint8)
    offsets = [(0, 0), (w, 0), (0, h), (w, h)]
    all_boxes = []
    for img, boxes, msk, (ox, oy) in zip(images[:4], boxes_list[:4], masks_list[:4], offsets):
        canvas[oy : oy + h, ox : ox + w] = img
        mask_canvas[oy : oy + h, ox : ox + w] = msk
        shifted = boxes.astype(np.float32) + np.array([ox, oy, ox, oy], dtype=np.float32)
        all_boxes.append(shifted)
    return canvas, np.vstack(all_boxes), mask_canvas


def cutmix_pair(
    img_a: np.ndarray, img_b: np.ndarray, y_a: np.ndarray, y_b: np.ndarray, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray, float]:
    h, w, _ = img_a.shape
    lam = float(rng.beta(1.0, 1.0))
    cut_rat = np.sqrt(1.0 - lam)
    cw, ch = max(1, int(w * cut_rat)), max(1, int(h * cut_rat))
    cx, cy = int(rng.integers(0, w)), int(rng.integers(0, h))
    x1, x2 = max(cx - cw // 2, 0), min(cx + cw // 2, w)
    y1, y2 = max(cy - ch // 2, 0), min(cy + ch // 2, h)
    out = img_a.copy()
    out[y1:y2, x1:x2] = img_b[y1:y2, x1:x2]
    lam_adj = 1.0 - ((x2 - x1) * (y2 - y1) / float(h * w))
    y_mix = lam_adj * y_a + (1.0 - lam_adj) * y_b
    return out, y_mix, float(lam_adj)


def entropy_triage_gate(
    probs: np.ndarray, conf_high: float, entropy_max: float
) -> dict[str, int]:
    p = np.clip(probs, 1e-8, 1.0)
    ent = -np.sum(p * np.log(p), axis=1)
    max_p = np.max(p, axis=1)
    auto = (max_p >= conf_high) & (ent <= entropy_max)
    discard = max_p < 0.40
    review = ~(auto | discard)
    return {
        "auto_accept": int(auto.sum()),
        "human_review": int(review.sum()),
        "low_conf_discard": int(discard.sum()),
    }


def clean_embeddings(
    embeddings: np.ndarray, dup_thresh: float, outlier_z: float
) -> tuple[list[int], list[int], list[int]]:
    """Remove near-duplicate embeddings by cosine similarity and outliers by L2-distance z-score."""
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    unit = embeddings / np.maximum(norms, 1e-8)
    sim = unit @ unit.T
    np.fill_diagonal(sim, -1.0)

    n = len(embeddings)
    duplicates: list[int] = []
    keep_mask = np.ones(n, dtype=bool)
    for i in range(n):
        if not keep_mask[i]:
            continue
        for j in range(i + 1, n):
            if keep_mask[j] and sim[i, j] >= dup_thresh:
                duplicates.append(j)
                keep_mask[j] = False

    kept_idx = np.where(keep_mask)[0]
    centroid = unit[kept_idx].mean(axis=0)
    dists = np.linalg.norm(unit[kept_idx] - centroid, axis=1)
    z = (dists - dists.mean()) / max(float(dists.std()), 1e-8)
    outliers = [int(kept_idx[k]) for k in range(len(kept_idx)) if z[k] > outlier_z]
    clean_idx = [int(i) for i in kept_idx if int(i) not in outliers]
    return clean_idx, duplicates, outliers


def run_expert(config: DataCentricConfig | None = None) -> dict:
    cfg = config or DataCentricConfig()
    seed_everything(cfg.seed)
    rng = np.random.default_rng(cfg.seed)
    with measure_latency() as timer:
        t = cfg.tile_size
        imgs = [rng.random((t, t, 3), dtype=np.float32) for _ in range(4)]
        boxes = [np.array([[4, 4, t // 2, t // 2]], dtype=np.float32) for _ in range(4)]
        masks = [np.zeros((t, t), dtype=np.uint8) for _ in range(4)]
        for m in masks:
            m[4 : t // 2, 4 : t // 2] = 1

        mosaic, mosaic_boxes, mosaic_mask = mosaic_4_panel(imgs, boxes, masks)
        ya = np.array([1.0, 0.0, 0.0], dtype=np.float32)
        yb = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        lam = float(rng.beta(cfg.mixup_alpha, cfg.mixup_alpha))
        mixup_y = lam * ya + (1.0 - lam) * yb
        cut_img, cut_y, lam_adj = cutmix_pair(imgs[0], imgs[1], ya, yb, rng)

        logits = rng.normal(0.0, 2.2, size=(20, 3))
        logits[:6, 0] += 4.5
        exp_l = np.exp(logits - logits.max(axis=1, keepdims=True))
        probs = exp_l / exp_l.sum(axis=1, keepdims=True)
        triage = entropy_triage_gate(probs, cfg.conf_high, cfg.entropy_max)

        # Create synthetic embeddings with 2 near-duplicates and 1 strong outlier
        base = rng.normal(0.0, 0.15, size=(12, 16))
        base[:, 0] += 1.0
        base[1] = base[0] + rng.normal(0.0, 0.002, size=16)
        base[5] = base[4] + rng.normal(0.0, 0.002, size=16)
        base[11] = -base[0] * 3.0
        clean_idx, dup_idx, out_idx = clean_embeddings(
            base, cfg.dup_cos_thresh, cfg.outlier_z_thresh
        )

    return {
        "mode": "expert",
        "mosaic_shape": list(mosaic.shape),
        "mosaic_box_count": int(len(mosaic_boxes)),
        "mosaic_mask_pixels": int(mosaic_mask.sum()),
        "mixup_label_sum": round(float(mixup_y.sum()), 4),
        "cutmix_shape": list(cut_img.shape),
        "cutmix_lam_adj": round(lam_adj, 4),
        "triage": triage,
        "dedup_removed": len(dup_idx),
        "outliers_removed": len(out_idx),
        "clean_remaining": len(clean_idx),
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch04 Expert", run_expert())

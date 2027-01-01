"""ch05 Expert: SAM-style prompt mask vs Contour ROI, LightGlue-style Sinkhorn matching & Letterbox."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image
from pydantic import BaseModel, Field

from shared.cv_backend import backend_name, save_comparison_grid
from shared.dataset_hub import load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


class FoundationROIConfig(BaseModel):
    seed: int = 42
    target_size: int = Field(default=128, ge=64, le=512)
    pos_point_yx: tuple[int, int] = (72, 64)
    neg_point_yx: tuple[int, int] = (50, 52)
    box_xyxy: tuple[int, int, int, int] = (22, 22, 106, 106)
    sinkhorn_iters: int = Field(default=15, ge=5)
    dustbin_score: float = 0.25


@dataclass
class LetterboxTransform:
    scale: float
    pad_left: int
    pad_top: int
    orig_hw: tuple[int, int]

    def forward_box(self, box_xyxy: np.ndarray) -> np.ndarray:
        off = np.array([self.pad_left, self.pad_top, self.pad_left, self.pad_top], dtype=np.float32)
        return box_xyxy.astype(np.float32) * self.scale + off

    def inverse_box(self, box_xyxy: np.ndarray) -> np.ndarray:
        off = np.array([self.pad_left, self.pad_top, self.pad_left, self.pad_top], dtype=np.float32)
        inv = (box_xyxy.astype(np.float32) - off) / max(self.scale, 1e-8)
        h, w = self.orig_hw
        inv[[0, 2]] = np.clip(inv[[0, 2]], 0.0, float(w))
        inv[[1, 3]] = np.clip(inv[[1, 3]], 0.0, float(h))
        return inv


def sam_prompt_vs_contour_roi(
    gray01: np.ndarray, pos_yx: tuple[int, int], neg_yx: tuple[int, int], box_xyxy: tuple[int, int, int, int]
) -> tuple[np.ndarray, np.ndarray]:
    """Prompt-guided attention mask (positive/negative point + box) vs classic threshold ROI."""
    h, w = gray01.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    py, px = pos_yx
    ny, nx = neg_yx
    x1, y1, x2, y2 = box_xyxy
    box_prior = ((xx >= x1) & (xx <= x2) & (yy >= y1) & (yy <= y2)).astype(np.float32)

    pos_dist = np.exp(-((yy - py) ** 2 + (xx - px) ** 2) / (2.0 * 38.0**2))
    pos_sim = np.exp(-((gray01 - gray01[py, px]) ** 2) / (2.0 * 0.13**2))
    neg_pen = 1.0 - 0.85 * np.exp(-((yy - ny) ** 2 + (xx - nx) ** 2) / (2.0 * 14.0**2)) * np.exp(
        -((gray01 - gray01[ny, nx]) ** 2) / (2.0 * 0.08**2)
    )

    sam_prob = box_prior * pos_dist * pos_sim * neg_pen
    sam_mask = sam_prob >= 0.25
    classic_mask = gray01 >= float(gray01.mean() + 0.35 * gray01.std())
    return sam_mask, classic_mask


def _softmax_rows(x: np.ndarray) -> np.ndarray:
    z = x - x.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / np.maximum(e.sum(axis=-1, keepdims=True), 1e-8)


def lightglue_sinkhorn_match(
    desc_a: np.ndarray, desc_b: np.ndarray, dustbin: float, iters: int
) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    """Compare LightGlue-style cross-attention + log-Sinkhorn vs greedy NN matching."""
    a = desc_a / np.maximum(np.linalg.norm(desc_a, axis=1, keepdims=True), 1e-8)
    b = desc_b / np.maximum(np.linalg.norm(desc_b, axis=1, keepdims=True), 1e-8)

    # Classic greedy mutual-less NN
    raw_sim = a @ b.T
    classic_matches = [(i, int(np.argmax(raw_sim[i]))) for i in range(len(a))]

    # Self/Cross-attention contextual refinement
    attn_a = _softmax_rows(a @ b.T / np.sqrt(a.shape[1])) @ b
    attn_b = _softmax_rows(b @ a.T / np.sqrt(b.shape[1])) @ a
    a_ctx = a + 0.35 * attn_a
    b_ctx = b + 0.35 * attn_b
    a_ctx /= np.maximum(np.linalg.norm(a_ctx, axis=1, keepdims=True), 1e-8)
    b_ctx /= np.maximum(np.linalg.norm(b_ctx, axis=1, keepdims=True), 1e-8)

    m, n = len(a_ctx), len(b_ctx)
    scores = a_ctx @ b_ctx.T
    # Augment with dustbin row/col for non-matchable outliers
    log_p = np.full((m + 1, n + 1), dustbin, dtype=np.float64)
    log_p[:m, :n] = scores * 6.0
    log_p[m, n] = 0.0

    for _ in range(iters):
        log_p -= np.log(np.maximum(np.exp(log_p - log_p.max(axis=1, keepdims=True)).sum(axis=1, keepdims=True), 1e-12)) + log_p.max(axis=1, keepdims=True)
        log_p -= np.log(np.maximum(np.exp(log_p - log_p.max(axis=0, keepdims=True)).sum(axis=0, keepdims=True), 1e-12)) + log_p.max(axis=0, keepdims=True)

    probs = np.exp(log_p[:m, :n])
    lg_matches: list[tuple[int, int]] = []
    for i in range(m):
        j = int(np.argmax(probs[i]))
        if int(np.argmax(probs[:, j])) == i and probs[i, j] >= 0.25:
            lg_matches.append((i, j))
    return classic_matches, lg_matches


def letterbox_image(img: np.ndarray, target_size: int) -> tuple[np.ndarray, LetterboxTransform]:
    h, w = img.shape[:2]
    scale = min(target_size / h, target_size / w)
    nh, nw = int(round(h * scale)), int(round(w * scale))
    resized = np.asarray(Image.fromarray(img).resize((nw, nh), Image.Resampling.BILINEAR), dtype=np.uint8)
    canvas = np.full((target_size, target_size, img.shape[2]), 114, dtype=np.uint8)
    top, left = (target_size - nh) // 2, (target_size - nw) // 2
    canvas[top : top + nh, left : left + nw] = resized
    return canvas, LetterboxTransform(scale=scale, pad_left=left, pad_top=top, orig_hw=(h, w))


def _mask_iou(pred: np.ndarray, gt: np.ndarray) -> float:
    return float(np.sum(pred & gt) / max(np.sum(pred | gt), 1))


def run_expert(config: FoundationROIConfig | None = None) -> dict:
    cfg = config or FoundationROIConfig()
    seed_everything(cfg.seed)
    rng = np.random.default_rng(cfg.seed)
    with measure_latency() as timer:
        plate = load_rgb_image("data/raw_8bit/defect_plate.png")
        gray01 = plate.mean(axis=2).astype(np.float32) / 255.0

        # Ground truth square part minus secondary dark sub-component
        yy, xx = np.mgrid[0 : gray01.shape[0], 0 : gray01.shape[1]]
        gt_part = (yy >= 24) & (yy < 104) & (xx >= 24) & (xx < 104)
        gt_sub = (yy >= 40) & (yy < 64) & (xx >= 42) & (xx < 68)
        gt_target = gt_part & ~gt_sub

        sam_mask, classic_mask = sam_prompt_vs_contour_roi(gray01, cfg.pos_point_yx, cfg.neg_point_yx, cfg.box_xyxy)
        iou_sam = _mask_iou(sam_mask, gt_target)
        iou_classic = _mask_iou(classic_mask, gt_target)

        # Deep matching benchmark: 20 true pairs + 8 unmatched distractors
        base_desc = rng.normal(0.0, 1.0, size=(20, 32))
        desc_a = np.vstack([base_desc, rng.normal(0.0, 1.0, size=(8, 32))])
        desc_b = np.vstack([base_desc + rng.normal(0.0, 0.12, size=(20, 32)), rng.normal(0.0, 1.0, size=(8, 32))])
        classic_m, lg_m = lightglue_sinkhorn_match(desc_a, desc_b, cfg.dustbin_score, cfg.sinkhorn_iters)
        true_set = {(i, i) for i in range(20)}
        prec_classic = sum(1 for m in classic_m if m in true_set) / max(len(classic_m), 1)
        prec_lg = sum(1 for m in lg_m if m in true_set) / max(len(lg_m), 1)

        tilted = load_rgb_image("data/raw_8bit/tilted_nameplate.png")
        lb_img, tf = letterbox_image(tilted, cfg.target_size)
        box = np.array([24.0, 16.0, 136.0, 112.0], dtype=np.float32)
        roundtrip_err = float(np.max(np.abs(tf.inverse_box(tf.forward_box(box)) - box)))

        out_path = save_comparison_grid(
            [plate, gt_target, classic_mask, sam_mask, tilted, lb_img],
            ["Defect Plate", "GT Target", f"Classic IoU={iou_classic:.2f}", f"SAM IoU={iou_sam:.2f}", "Tilted Input", "Letterbox 128"],
            "ch05_sam_lightglue_letterbox.png",
        )

    return {
        "mode": "expert",
        "backend": backend_name(),
        "classic_roi_iou": round(iou_classic, 4),
        "sam_prompt_roi_iou": round(iou_sam, 4),
        "matching_precision": {
            "classic_nn": round(prec_classic, 4),
            "lightglue_sinkhorn": round(prec_lg, 4),
        },
        "matching_counts": {"classic_nn": len(classic_m), "lightglue_sinkhorn": len(lg_m)},
        "letterbox_hw": list(lb_img.shape[:2]),
        "bbox_roundtrip_err": round(roundtrip_err, 6),
        "saved_preview": str(out_path.relative_to(_REPO_ROOT)),
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch05 Expert", run_expert())

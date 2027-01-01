"""ch02 Expert: Pydantic 설정 기반 산술·히스토그램 스트레칭·양방향 엠보싱·레거시 카툰 필터 통합 파이프라인."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from pydantic import BaseModel, Field
from scipy.ndimage import convolve, gaussian_filter, median_filter, sobel, uniform_filter

from shared.cv_backend import backend_name, get_cv2, plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


class LegacyFilterConfig(BaseModel):
    seed: int = 42
    primary_image: str = "data/raw_8bit/pcb_uneven_light.png"
    secondary_image: str = "data/raw_8bit/defect_plate.png"
    blend_alpha: float = Field(default=0.6, ge=0.0, le=1.0)
    contrast_alpha: float = Field(default=1.5, ge=0.5, le=3.0)
    stretch_low_pct: float = Field(default=1.0, ge=0.0, le=10.0)
    stretch_high_pct: float = Field(default=99.0, ge=90.0, le=100.0)
    cartoon_median_size: int = Field(default=5, ge=3)
    sigma_s: float = Field(default=64.0, ge=1.0, le=200.0)
    sigma_r: float = Field(default=0.25, gt=0.0, le=1.0)


def _stretch(gray: np.ndarray, lo_p: float, hi_p: float) -> np.ndarray:
    lo, hi = np.percentile(gray, [lo_p, hi_p])
    return np.clip((gray.astype(np.float32) - float(lo)) / max(float(hi - lo), 1.0) * 255.0, 0, 255).astype(np.uint8)


def _dual_emboss_max(gray: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    k1 = np.array([[0, -1, -1], [1, 0, -1], [1, 1, 0]], dtype=np.float32)
    k2 = np.array([[-1, -1, 0], [-1, 0, 1], [0, 1, 1]], dtype=np.float32)
    cv2 = get_cv2()
    if cv2 is not None:
        off = np.full_like(gray, 128, dtype=np.uint8)
        o1 = cv2.add(cv2.filter2D(gray, -1, k1), off)
        o2 = cv2.add(cv2.filter2D(gray, -1, k2), off)
    else:
        o1 = np.clip(np.clip(np.rint(convolve(gray.astype(np.float32), k1[::-1, ::-1], mode="reflect")), 0, 255) + 128.0, 0, 255).astype(np.uint8)
        o2 = np.clip(np.clip(np.rint(convolve(gray.astype(np.float32), k2[::-1, ::-1], mode="reflect")), 0, 255) + 128.0, 0, 255).astype(np.uint8)
    return o1, o2, np.maximum(o1, o2)


def _cartoon_pair(rgb: np.ndarray, median_size: int, sigma_s: float, sigma_r: float) -> tuple[np.ndarray, np.ndarray, float]:
    cv2 = get_cv2()
    if cv2 is not None:
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        edges1 = cv2.bitwise_not(cv2.Canny(bgr, 100, 200))
        gray = cv2.medianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), median_size)
        edges2 = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 7, 7)
        dst_rec = cv2.edgePreservingFilter(bgr, flags=1, sigma_s=sigma_s, sigma_r=sigma_r)
        dst_norm = cv2.edgePreservingFilter(bgr, flags=2, sigma_s=sigma_s, sigma_r=sigma_r)
        c1 = cv2.cvtColor(cv2.bitwise_and(dst_norm, dst_norm, mask=edges1), cv2.COLOR_BGR2RGB)
        c2 = cv2.cvtColor(cv2.bitwise_and(dst_norm, dst_norm, mask=edges2), cv2.COLOR_BGR2RGB)
        mae = float(np.mean(np.abs(dst_rec.astype(np.float32) - dst_norm.astype(np.float32))))
        return c1, c2, mae

    gray = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.float32)
    gmag = np.hypot(sobel(gaussian_filter(gray, 1.0), axis=1), sobel(gaussian_filter(gray, 1.0), axis=0))
    edges1 = np.where(gmag < 95.0, 255, 0).astype(np.uint8)
    gmed = median_filter(gray, size=median_size)
    edges2 = np.where(gmed > uniform_filter(gmed, size=7, mode="reflect") - 7.0, 255, 0).astype(np.uint8)
    med_rgb = np.stack([median_filter(rgb[..., c], size=3) for c in range(3)], axis=-1).astype(np.float32)
    gauss_rgb = np.stack([gaussian_filter(med_rgb[..., c], sigma=max(sigma_s / 32.0, 1.0)) for c in range(3)], axis=-1)
    diff = np.linalg.norm(med_rgb - gauss_rgb, axis=-1, keepdims=True) / 255.0
    dst_norm = np.clip(np.exp(-(diff * diff) / max(2.0 * sigma_r * sigma_r, 1e-4)) * gauss_rgb + (1.0 - np.exp(-(diff * diff) / max(2.0 * sigma_r * sigma_r, 1e-4))) * med_rgb, 0, 255).astype(np.uint8)
    dst_rec = np.clip(0.5 * gauss_rgb + 0.5 * med_rgb, 0, 255).astype(np.uint8)
    c1 = np.where(edges1[..., None] > 0, dst_norm, 0).astype(np.uint8)
    c2 = np.where(edges2[..., None] > 0, dst_norm, 0).astype(np.uint8)
    mae = float(np.mean(np.abs(dst_rec.astype(np.float32) - dst_norm.astype(np.float32))))
    return c1, c2, mae


def run_expert(config: LegacyFilterConfig | None = None) -> dict:
    """산술 블렌딩, 히스토그램 스트레칭, 양방향 엠보싱, 카툰 필터 통합 파이프라인을 실행합니다."""
    cfg = config or LegacyFilterConfig()
    seed_everything(cfg.seed)

    with measure_latency() as timer:
        pcb = load_rgb_image(cfg.primary_image)
        plate = load_rgb_image(cfg.secondary_image)
        gray = np.clip(0.299 * pcb[..., 0] + 0.587 * pcb[..., 1] + 0.114 * pcb[..., 2], 0, 255).astype(np.uint8)

        blended = np.clip(
            cfg.blend_alpha * pcb.astype(np.float32) + (1.0 - cfg.blend_alpha) * plate.astype(np.float32),
            0,
            255,
        ).astype(np.uint8)
        low_c = np.clip(gray.astype(np.float32) * 0.42 + 68.0, 0, 255).astype(np.uint8)
        stretched = _stretch(low_c, cfg.stretch_low_pct, cfg.stretch_high_pct)
        emb1, emb2, emb_max = _dual_emboss_max(gray)
        cartoon1, cartoon2, epf_mae = _cartoon_pair(plate, cfg.cartoon_median_size, cfg.sigma_s, cfg.sigma_r)

        out_path = plot_and_show_panels(
            [
                {"title": "Alpha Blended", "image": blended},
                {"title": "Stretched Gray", "image": stretched, "cmap": "gray"},
                {"title": "Stretched Histogram", "hist_gray": stretched},
                {"title": "Dual Emboss Max", "image": emb_max, "cmap": "gray"},
                {"title": "Cartoon1 (Thin Canny)", "image": cartoon1},
                {"title": "Cartoon2 (Thick Median)", "image": cartoon2},
            ],
            out_name="ch02_expert_filters.png",
            suptitle="ch02 Expert: Blending, Histogram Stretching, Emboss Max & Cartoon",
        )

    rel_out = str(out_path.relative_to(_REPO_ROOT))
    return {
        "mode": "expert",
        "backend": backend_name(),
        "source_images": [cfg.primary_image, cfg.secondary_image],
        "blended_mean": round(float(blended.mean()), 2),
        "stretch_std_gain": round(float(stretched.std() - low_c.std()), 2),
        "emboss_stats": {
            "out1_mean": round(float(emb1.mean()), 2),
            "out2_mean": round(float(emb2.mean()), 2),
            "max_mean": round(float(emb_max.mean()), 2),
        },
        "cartoon_stats": {
            "recurs_vs_normconv_mae": round(epf_mae, 3),
            "cartoon1_mean": round(float(cartoon1.mean()), 2),
            "cartoon2_mean": round(float(cartoon2.mean()), 2),
        },
        "visual_output": rel_out,
        "saved_preview": rel_out,
        "latency_ms": round(timer.elapsed_ms, 3),
    }


if __name__ == "__main__":
    print_report("ch02 Expert", run_expert())

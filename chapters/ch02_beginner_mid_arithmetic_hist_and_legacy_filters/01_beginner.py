"""ch02 Beginner: 포화 연산, 알파 블렌딩, 히스토그램 스트레칭 및 양방향 엠보싱 입문 통합 실습."""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from scipy.ndimage import convolve

from shared.cv_backend import backend_name, get_cv2, plot_and_show_panels, show_image
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def run_beginner() -> dict:
    """입문자 중(Beginner-Mid) 산술·블렌딩·히스토그램 스트레칭·엠보싱 핵심 실습을 실행합니다."""
    seed_everything(42)

    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    plate = load_rgb_image("data/raw_8bit/defect_plate.png")
    cv2 = get_cv2()

    # 1. 포화 연산 vs uint8 오버플로우 (+80)
    overflow = (pcb + np.uint8(80)).astype(np.uint8)
    if cv2 is not None:
        saturated = cv2.add(pcb, np.full_like(pcb, 80, dtype=np.uint8))
        blended = cv2.addWeighted(pcb, 0.6, plate, 0.4, 0.0)
        gray = cv2.cvtColor(pcb, cv2.COLOR_RGB2GRAY)
    else:
        saturated = np.clip(pcb.astype(np.int16) + 80, 0, 255).astype(np.uint8)
        blended = np.clip(0.6 * pcb.astype(np.float32) + 0.4 * plate.astype(np.float32), 0, 255).astype(np.uint8)
        gray = np.clip(0.299 * pcb[..., 0] + 0.587 * pcb[..., 1] + 0.114 * pcb[..., 2], 0, 255).astype(np.uint8)

    # 2. 히스토그램 스트레칭 (저대비 영상 복원)
    low_c = np.clip(gray.astype(np.float32) * 0.45 + 65.0, 0, 255).astype(np.uint8)
    lo, hi = np.percentile(low_c, [1.0, 99.0])
    stretched = np.clip((low_c.astype(np.float32) - float(lo)) / max(float(hi - lo), 1.0) * 255.0, 0, 255).astype(np.uint8)

    # 3. 레거시 양방향 엠보싱 결합 (etc/legacy_codes/embossings.py)
    k1 = np.array([[0, -1, -1], [1, 0, -1], [1, 1, 0]], dtype=np.float32)
    k2 = np.array([[-1, -1, 0], [-1, 0, 1], [0, 1, 1]], dtype=np.float32)
    if cv2 is not None:
        e1 = cv2.add(cv2.filter2D(gray, -1, k1), np.full_like(gray, 128))
        e2 = cv2.add(cv2.filter2D(gray, -1, k2), np.full_like(gray, 128))
    else:
        e1_raw = np.clip(np.rint(convolve(gray.astype(np.float32), k1[::-1, ::-1], mode="reflect")), 0, 255)
        e2_raw = np.clip(np.rint(convolve(gray.astype(np.float32), k2[::-1, ::-1], mode="reflect")), 0, 255)
        e1 = np.clip(e1_raw + 128.0, 0, 255).astype(np.uint8)
        e2 = np.clip(e2_raw + 128.0, 0, 255).astype(np.uint8)
    emboss_max = np.maximum(e1, e2)

    imshow_meta = show_image("ch02 Beginner - Dual Emboss Max", emboss_max, out_name="ch02_beginner_emboss.png")
    out_path = plot_and_show_panels(
        [
            {"title": "uint8 Overflow (+80)", "image": overflow},
            {"title": "Saturated Add (+80)", "image": saturated},
            {"title": "Alpha Blend (0.6/0.4)", "image": blended},
            {"title": "Stretched Gray", "image": stretched, "cmap": "gray"},
            {"title": "Dual Emboss Max", "image": emboss_max, "cmap": "gray"},
        ],
        out_name="ch02_beginner_summary.png",
        suptitle="ch02 Beginner: Arithmetic, Stretching & Dual Embossing",
    )

    return {
        "mode": "beginner",
        "backend": backend_name(),
        "overflow_mean": round(float(overflow.mean()), 2),
        "saturated_mean": round(float(saturated.mean()), 2),
        "blended_mean": round(float(blended.mean()), 2),
        "low_contrast_std": round(float(low_c.std()), 2),
        "stretched_std": round(float(stretched.std()), 2),
        "emboss_max_mean": round(float(emboss_max.mean()), 2),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
        "imshow_saved_path": imshow_meta["saved_path"],
    }


if __name__ == "__main__":
    print_report("ch02 Beginner", run_beginner())

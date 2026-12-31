"""ch05 Step 03: 종횡비 보존 Letterbox 리사이즈 및 대칭 패딩 삽입.

[기능 목적]
비정방형 산업 영상(`data/raw_8bit/tilted_nameplate.png`, `128x160`)을
객체 검출기 정방형 입력(`128x128`)에 맞출 때, 단순 강제 리사이즈(Stretch)는
가로·세로 비율을 일그러뜨려 소형 결함·문자 형태를 훼손합니다.
`Letterbox` 스케일링과 대칭 회색 패딩(`114`)으로 종횡비를 100% 보존하는 과정을 확인합니다.

[핵심 수식/원리]
1. 종횡비 보존 등방성 스케일(Isotropic Scale):
   scale = min(dst_size / H, dst_size / W)
   (new_h, new_w) = (round(H * scale), round(W * scale))
2. 대칭 여백(Symmetric Padding) 계산:
   pad_top = (dst_size - new_h) // 2
   pad_left = (dst_size - new_w) // 2
   pad_bottom = dst_size - new_h - pad_top
   pad_right = dst_size - new_w - pad_left

[01_beginner.py / 02_expert.py 와의 연결점]
- `01_beginner.py`의 `letterbox_resize()` 및 `02_expert.py`의 `letterbox_image()`를
  단순 Stretch 리사이즈와의 종횡비 왜곡 비교 실습으로 분리했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


def letterbox_resize(
    img: np.ndarray,
    dst_size: int = 128,
    pad_value: int = 114,
) -> tuple[np.ndarray, dict[str, int | float | list[int]]]:
    """종횡비를 유지한 채 dst_size x dst_size 캔버스 중앙에 배치하고 대칭 패딩을 채웁니다."""
    # [1단계] 원본 크기 (H, W) 확인 및 최소 비율 스케일 계산
    h, w = img.shape[:2]
    scale = min(dst_size / h, dst_size / w)
    nh, nw = int(round(h * scale)), int(round(w * scale))

    # [2단계] Bilinear 보간으로 유효 콘텐츠 리사이즈
    resized = np.asarray(Image.fromarray(img).resize((nw, nh), Image.Resampling.BILINEAR), dtype=np.uint8)

    # [3단계] YOLO 표준 패딩 색(114, 중간 회색) 캔버스 생성 및 중앙 정렬 배치
    canvas = np.full((dst_size, dst_size, img.shape[2]), pad_value, dtype=np.uint8)
    pad_top = (dst_size - nh) // 2
    pad_left = (dst_size - nw) // 2
    pad_bottom = dst_size - nh - pad_top
    pad_right = dst_size - nw - pad_left
    canvas[pad_top : pad_top + nh, pad_left : pad_left + nw] = resized

    meta = {
        "orig_hw": [h, w],
        "resized_content_hw": [nh, nw],
        "output_hw": [dst_size, dst_size],
        "scale": round(float(scale), 6),
        "pad_ltrb": [pad_left, pad_top, pad_right, pad_bottom],
        "pad_value": pad_value,
    }
    return canvas, meta


def run_step(target_size: int = 128) -> dict:
    """Letterbox 종횡비 보존 리사이즈 및 단순 Stretch 대비 왜곡률 검증."""
    seed_everything(42)

    with measure_latency() as timer:
        # [1단계] 비정방형(128x160) 기울어진 명판 영상 로드
        tilted = load_rgb_image("data/raw_8bit/tilted_nameplate.png")
        h, w = tilted.shape[:2]

        # [2단계] Letterbox 리사이즈 수행
        lb_img, meta = letterbox_resize(tilted, dst_size=target_size, pad_value=114)
        nh, nw = meta["resized_content_hw"]  # type: ignore[misc]

        # [3단계] 원본 종횡비(W/H) vs Letterbox 콘텐츠 종횡비 vs 강제 Stretch 종횡비 비교
        orig_ar = w / h
        lb_content_ar = nw / nh
        stretch_ar = target_size / target_size

        # 패딩 영역 비율 확인 (상하 여백이 정확히 114로 채워졌는지 점검)
        pad_top = int(meta["pad_ltrb"][1])  # type: ignore[index]
        top_pad_is_exact = bool(np.all(lb_img[:pad_top, :, :] == 114)) if pad_top > 0 else True

    # [4단계] 강제 Stretch 영상 생성 및 Letterbox 대비 종횡비 보존 비교 시각화 저장
    stretch_img = np.asarray(
        Image.fromarray(tilted).resize((target_size, target_size), Image.Resampling.BILINEAR),
        dtype=np.uint8,
    )
    out_path = plot_and_show_panels(
        [
            {"title": f"1. Original ({h}x{w}, AR={orig_ar:.2f})", "image": tilted},
            {"title": f"2. Letterbox ({target_size}x{target_size}, AR={lb_content_ar:.2f})", "image": lb_img},
            {"title": f"3. Forced Stretch (AR={stretch_ar:.2f})", "image": stretch_img},
            {
                "title": "4. Aspect Ratio Error",
                "x": ["Letterbox", "Stretch"],
                "y": [round(abs(lb_content_ar - orig_ar), 6), round(abs(stretch_ar - orig_ar), 6)],
                "kind": "bar",
            },
        ],
        out_name="ch08_step03_letterbox_resize.png",
        suptitle="ch08 Step 03: Letterbox Aspect-Preserving Resize vs Forced Stretch",
    )

    return {
        "step": "step03",
        "feature": "letterbox_aspect_resize",
        "letterbox_meta": meta,
        "aspect_ratio": {
            "original_w_over_h": round(orig_ar, 4),
            "letterbox_content_w_over_h": round(lb_content_ar, 4),
            "stretch_resize_w_over_h": round(stretch_ar, 4),
            "letterbox_ar_error": round(abs(lb_content_ar - orig_ar), 6),
            "stretch_ar_error": round(abs(stretch_ar - orig_ar), 6),
        },
        "top_pad_exact_114": top_pad_is_exact,
        "latency_ms": round(timer.elapsed_ms, 3),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch05 Step 03: Letterbox Aspect-Preserving Resize", run_step())

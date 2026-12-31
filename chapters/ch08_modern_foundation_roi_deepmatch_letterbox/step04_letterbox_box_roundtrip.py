"""ch05 Step 04: LetterboxTransform 바운딩박스 정변환(forward_box) 및 역변환(inverse_box) 왕복 검증.

[기능 목적]
객체 검출 모델이 Letterbox 변환된 정방형(`128x128`) 입력에서 예측한 바운딩박스를
실제 현장 카메라의 원본 비정방형(`128x160`) 좌표계로 정확히 되돌리기 위해,
`LetterboxTransform` 클래스의 정변환(`forward_box`)과 역변환(`inverse_box`)이
수치 오차 없이(`0.0`) 왕복 복원되는지 검증합니다.

[핵심 수식/원리]
1. 정변환(Original -> Letterbox Canvas):
   x_lb = x_orig * scale + pad_left
   y_lb = y_orig * scale + pad_top
2. 역변환(Letterbox Canvas -> Original, 경계 클리핑 포함):
   x_orig = clip((x_lb - pad_left) / scale, 0, orig_w)
   y_orig = clip((y_lb - pad_top)  / scale, 0, orig_h)
   -> 실무에서 `pad_left`, `pad_top`을 빼지 않고 단순히 `scale`로만 나누면
      검출 박스가 패딩 크기만큼 한쪽으로 밀리는 심각한 좌표 오류가 발생합니다.

[01_beginner.py / 02_expert.py 와의 연결점]
- `02_expert.py`의 `LetterboxTransform` 데이터클래스를 독립 검증 스크립트로 분리하고,
  패딩 오프셋 누락 시 발생하는 오차까지 함께 비교합니다.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image, ImageDraw

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_json, load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


@dataclass
class LetterboxTransform:
    """Letterbox 좌표 정변환·역변환 메타데이터 및 바운딩박스 매핑기."""

    scale: float
    pad_left: int
    pad_top: int
    orig_hw: tuple[int, int]

    def forward_box(self, box_xyxy: np.ndarray) -> np.ndarray:
        """원본 좌표계의 [x1, y1, x2, y2] 박스를 Letterbox 캔버스 좌표계로 변환합니다."""
        off = np.array([self.pad_left, self.pad_top, self.pad_left, self.pad_top], dtype=np.float32)
        return box_xyxy.astype(np.float32) * self.scale + off

    def inverse_box(self, box_xyxy: np.ndarray) -> np.ndarray:
        """Letterbox 캔버스 좌표계의 박스를 원본 이미지 좌표계로 역변환합니다."""
        off = np.array([self.pad_left, self.pad_top, self.pad_left, self.pad_top], dtype=np.float32)
        inv = (box_xyxy.astype(np.float32) - off) / max(self.scale, 1e-8)
        h, w = self.orig_hw
        inv[[0, 2]] = np.clip(inv[[0, 2]], 0.0, float(w))
        inv[[1, 3]] = np.clip(inv[[1, 3]], 0.0, float(h))
        return inv


def build_letterbox_transform(img: np.ndarray, target_size: int = 128) -> tuple[np.ndarray, LetterboxTransform]:
    """이미지를 Letterbox 리사이즈하고 대응하는 LetterboxTransform 객체를 반환합니다."""
    h, w = img.shape[:2]
    scale = min(target_size / h, target_size / w)
    nh, nw = int(round(h * scale)), int(round(w * scale))
    resized = np.asarray(Image.fromarray(img).resize((nw, nh), Image.Resampling.BILINEAR), dtype=np.uint8)
    canvas = np.full((target_size, target_size, img.shape[2]), 114, dtype=np.uint8)
    top, left = (target_size - nh) // 2, (target_size - nw) // 2
    canvas[top : top + nh, left : left + nw] = resized
    return canvas, LetterboxTransform(scale=scale, pad_left=left, pad_top=top, orig_hw=(h, w))


def run_step(target_size: int = 128) -> dict:
    """바운딩박스 및 명판 코너 기반 박스 왕복(forward -> inverse) 오차 0.0 검증."""
    seed_everything(42)

    with measure_latency() as timer:
        # [1단계] tilted_nameplate.png 및 실측 코너 메타데이터 로드
        tilted = load_rgb_image("data/raw_8bit/tilted_nameplate.png")
        meta = load_json("data/annotations/nameplate_corners.json")
        lb_canvas, tf = build_letterbox_transform(tilted, target_size=target_size)

        # [2단계] 기준 박스 + 코너 외접 박스 2종에 대해 정변환 -> 역변환 왕복 실행
        corners = np.asarray(meta["dst_tilted_corners_xy"], dtype=np.float32)
        tight_box = np.array(
            [corners[:, 0].min(), corners[:, 1].min(), corners[:, 0].max(), corners[:, 1].max()],
            dtype=np.float32,
        )
        base_box = np.array([24.0, 16.0, 136.0, 112.0], dtype=np.float32)

        base_lb = tf.forward_box(base_box)
        base_back = tf.inverse_box(base_lb)
        tight_lb = tf.forward_box(tight_box)
        tight_back = tf.inverse_box(tight_lb)

        # [3단계] 왕복 최대 오차 계산 및 패딩 오프셋 누락 시 발생하는 오차 대조
        base_roundtrip_err = float(np.max(np.abs(base_back - base_box)))
        tight_roundtrip_err = float(np.max(np.abs(tight_back - tight_box)))
        naive_no_pad_back = base_lb / tf.scale
        naive_err = float(np.max(np.abs(naive_no_pad_back - base_box)))

    # [4단계] 원본/Letterbox/역변환 박스 및 패딩 누락 오차 시각화 저장
    def _draw_boxes(arr: np.ndarray, items: list[tuple[np.ndarray, tuple[int, int, int]]]) -> np.ndarray:
        pil = Image.fromarray(arr.copy())
        drw = ImageDraw.Draw(pil)
        for box, color in items:
            drw.rectangle([float(box[0]), float(box[1]), float(box[2]), float(box[3])], outline=color, width=2)
        return np.asarray(pil, dtype=np.uint8)

    orig_vis = _draw_boxes(tilted, [(base_box, (0, 255, 128)), (tight_box, (0, 200, 255))])
    lb_vis = _draw_boxes(lb_canvas, [(base_lb, (0, 255, 128)), (tight_lb, (0, 200, 255))])
    compare_vis = _draw_boxes(tilted, [(base_back, (0, 255, 128)), (naive_no_pad_back, (255, 64, 64))])

    out_path = plot_and_show_panels(
        [
            {"title": "1. Orig Boxes (Base & Tight)", "image": orig_vis},
            {"title": "2. Letterbox Canvas Boxes", "image": lb_vis},
            {"title": "3. Restored vs Naive (Red=Bug)", "image": compare_vis},
            {
                "title": "4. Max Box Error (px)",
                "x": ["Roundtrip", "Tight", "Naive(NoPad)"],
                "y": [round(base_roundtrip_err, 6), round(tight_roundtrip_err, 6), round(naive_err, 2)],
                "kind": "bar",
            },
        ],
        out_name="ch08_step04_letterbox_roundtrip.png",
        suptitle="ch08 Step 04: Letterbox Box Forward/Inverse Roundtrip Verification",
    )

    return {
        "step": "step04",
        "feature": "letterbox_box_roundtrip",
        "transform": {
            "orig_hw": list(tf.orig_hw),
            "target_size": target_size,
            "scale": round(tf.scale, 6),
            "pad_left": tf.pad_left,
            "pad_top": tf.pad_top,
        },
        "base_box_orig": [round(float(v), 2) for v in base_box],
        "base_box_letterbox": [round(float(v), 2) for v in base_lb],
        "base_box_restored": [round(float(v), 2) for v in base_back],
        "bbox_roundtrip_err": round(base_roundtrip_err, 6),
        "tight_nameplate_roundtrip_err": round(tight_roundtrip_err, 6),
        "naive_inverse_without_pad_err": round(naive_err, 2),
        "latency_ms": round(timer.elapsed_ms, 3),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch05 Step 04: Letterbox Box Roundtrip", run_step())

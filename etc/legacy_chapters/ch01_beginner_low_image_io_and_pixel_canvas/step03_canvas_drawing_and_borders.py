"""ch01 Step 03: 빈 캔버스 도형/텍스트 드로잉 및 5종 가장자리 패딩(Border Mode) 비교.

기능 목적:
    1. 검정/어두운 빈 캔버스(`np.zeros`) 위에 직선, 사각형, 원, 다각형, 텍스트를 직접 그려
       객체 탐지·검수 결과를 시각화하는 기본 도형 API를 익힙니다.
    2. 3×3 이상 커널 합성곱이나 이미지 경계 확장 시 필수적인 5가지 패딩 모드
       (`constant`, `replicate`, `reflect`, `wrap`, `reflect_101`)의 경계 픽셀 복제 규칙을 비교합니다.

핵심 원리:
    - OpenCV `copyMakeBorder` ↔ NumPy `np.pad` 대응 관계:
      1) `BORDER_CONSTANT`    (`constant`): `iiiiii | abcdefgh | iiiiiii` (고정 색상 채우기)
      2) `BORDER_REPLICATE`   (`edge`)    : `aaaaaa | abcdefgh | hhhhhhh` (끝 픽셀 반복)
      3) `BORDER_REFLECT`     (`symmetric`): `fedcba | abcdefgh | hgfedcb` (경계 픽셀 포함 대칭 반사)
      4) `BORDER_WRAP`        (`wrap`)    : `cdefgh | abcdefgh | abcdefg` (반대편 순환 래핑)
      5) `BORDER_REFLECT_101` (`reflect`) : `gfedcb | abcdefgh | gfedcba` (경계 픽셀 제외 대칭 반사, OpenCV 기본값)
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from PIL import Image, ImageDraw

from shared.cv_backend import backend_name, get_cv2, plot_and_show_panels, show_image
from shared.dataset_hub import load_rgb_image
from shared.env_config import print_report, seed_everything


def draw_shapes_canvas(height: int = 240, width: int = 320) -> np.ndarray:
    """빈 캔버스 위에 직선·사각형·원·다각형·텍스트를 그립니다."""
    cv2 = get_cv2()
    canvas = np.full((height, width, 3), fill_value=24, dtype=np.uint8)
    poly_pts = np.array([[220, 45], [295, 75], [275, 145], [205, 120]], dtype=np.int32)

    if cv2 is not None:
        cv2.line(canvas, (20, 30), (140, 30), (80, 200, 255), thickness=3)
        cv2.rectangle(canvas, (20, 55), (130, 140), (90, 230, 130), thickness=2)
        cv2.circle(canvas, (175, 95), 34, (255, 190, 60), thickness=-1)
        cv2.polylines(canvas, [poly_pts], isClosed=True, color=(255, 95, 130), thickness=2)
        cv2.putText(
            canvas,
            "CV Canvas Demo",
            (22, 205),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            (240, 245, 255),
            thickness=2,
            lineType=cv2.LINE_AA,
        )
        return canvas

    # Pillow 폴백 드로잉
    pil_img = Image.fromarray(canvas)
    draw = ImageDraw.Draw(pil_img)
    draw.line([(20, 30), (140, 30)], fill=(80, 200, 255), width=3)
    draw.rectangle([20, 55, 130, 140], outline=(90, 230, 130), width=2)
    draw.ellipse([175 - 34, 95 - 34, 175 + 34, 95 + 34], fill=(255, 190, 60))
    draw.polygon([tuple(p) for p in poly_pts.tolist()], outline=(255, 95, 130), width=2)
    draw.text((22, 192), "CV Canvas Demo", fill=(240, 245, 255))
    return np.asarray(pil_img, dtype=np.uint8)


def apply_five_borders(img: np.ndarray, pad: int = 28) -> dict[str, np.ndarray]:
    """5종 가장자리 패딩(constant, replicate, reflect, wrap, reflect_101)을 적용합니다."""
    cv2 = get_cv2()
    if cv2 is not None:
        return {
            "constant": cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(240, 90, 70)),
            "replicate": cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_REPLICATE),
            "reflect": cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_REFLECT),
            "wrap": cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_WRAP),
            "reflect_101": cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_REFLECT_101),
        }

    # NumPy np.pad 1:1 대응 폴백 (RGB 3차원 채널 축은 패딩하지 않음)
    pad_w = ((pad, pad), (pad, pad), (0, 0))
    const_border = np.empty((img.shape[0] + 2 * pad, img.shape[1] + 2 * pad, 3), dtype=np.uint8)
    const_border[:, :] = [240, 90, 70]
    const_border[pad : pad + img.shape[0], pad : pad + img.shape[1]] = img

    return {
        "constant": const_border,
        "replicate": np.pad(img, pad_w, mode="edge"),
        "reflect": np.pad(img, pad_w, mode="symmetric"),
        "wrap": np.pad(img, pad_w, mode="wrap"),
        "reflect_101": np.pad(img, pad_w, mode="reflect"),
    }


def run_step() -> dict:
    """ch01 Step 03 독립 실습을 실행하고 도형/패딩 비교 결과를 반환합니다."""
    seed_everything(42)

    # [1단계] 빈 캔버스 위 5종 도형·텍스트 드로잉
    canvas = draw_shapes_canvas(height=240, width=320)

    # [2단계] PCB 중앙 패치를 잘라 5종 경계 패딩 비교
    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    patch = pcb[24:104, 24:104]  # 80x80x3
    borders = apply_five_borders(patch, pad=28)

    # [3단계] 캔버스 + 5종 패딩 결과를 6패널 그리드로 시각화
    panels = [{"title": "Canvas Drawings", "image": canvas}]
    for mode_name, padded_img in borders.items():
        panels.append({"title": f"border: {mode_name}", "image": padded_img})

    out_path = plot_and_show_panels(
        panels,
        out_name="ch01_step03_canvas_and_borders.png",
        suptitle="ch01 Step 03: Canvas Drawing & 5 Border Padding Modes",
    )
    imshow_meta = show_image(
        "ch01 Step 03 - Canvas Shapes",
        canvas,
        out_name="ch01_step03_canvas_only.png",
    )

    return {
        "step": "step03_canvas_drawing_and_borders",
        "feature": "Empty canvas drawing (line/rect/circle/poly/text) and 5 border padding modes",
        "backend": backend_name(),
        "canvas_shape": list(canvas.shape),
        "canvas_non_bg_ratio": round(float(np.any(canvas != 24, axis=-1).mean()), 4),
        "border_modes": list(borders.keys()),
        "padded_shape": list(borders["reflect_101"].shape),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
        "imshow_saved_path": imshow_meta["saved_path"],
    }


if __name__ == "__main__":
    print_report("ch01 Step 03: Canvas Drawing & Borders", run_step())

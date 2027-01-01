"""ch02 Step 03: 레거시 양방향 엠보싱 결합(`etc/legacy_codes/embossings.py` 원형 충실 재현).

기능 목적:
    1. 기존 코드 `etc/legacy_codes/embossings.py`의 **좌하향(`kernel1`)** 및 **우하향(`kernel2`)**
       3×3 엠보싱 커널과 `+128` 중간 회색 오프셋(`cv2.add(cv2.filter2D(gray, -1, kernel), 128)`)을
       그대로 재현합니다.
    2. 레거시 코드의 이중 `for` 루프(`max(output1[i, j], output2[i, j])`)를 벡터화된 NumPy 연산
       `np.maximum(output1, output2)`으로 대체해 성능과 가독성을 함께 개선합니다.
    3. 단일 방향 엠보싱(`output1`, `output2`)과 양방향 최댓값 결합(`output`)의 입체감 차이를 시각화합니다.

핵심 커널 (원형 그대로):
    - `kernel1` (좌하향 엠보싱): `[[0, -1, -1], [1, 0, -1], [1, 1, 0]]`
    - `kernel2` (우하향 엠보싱): `[[-1, -1, 0], [-1, 0, 1], [0, 1, 1]]`
"""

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

# etc/legacy_codes/embossings.py 원형 커널 정의
KERNEL1_BOTTOM_LEFT = np.array(
    [
        [0, -1, -1],
        [1, 0, -1],
        [1, 1, 0],
    ],
    dtype=np.float32,
)

KERNEL2_BOTTOM_RIGHT = np.array(
    [
        [-1, -1, 0],
        [-1, 0, 1],
        [0, 1, 1],
    ],
    dtype=np.float32,
)


def legacy_emboss_2d(gray: np.ndarray, kernel: np.ndarray, offset: int = 128) -> np.ndarray:
    """etc/legacy_codes/embossings.py와 동일하게 filter2D(-1) 후 uint8 128을 포화 덧셈합니다."""
    cv2 = get_cv2()
    y_offset = np.full(gray.shape, offset, dtype=np.uint8)
    if cv2 is not None:
        filtered = cv2.filter2D(gray, -1, kernel)
        return cv2.add(filtered, y_offset)
    # SciPy 폴백: cv2.filter2D(uint8, ddepth=-1)의 uint8 포화 후 +128 포화 덧셈 모사
    # 참고: OpenCV filter2D는 상관계수(correlation) 방식이므로 커널 뒤집기 없이 적용합니다.
    filtered_f = convolve(gray.astype(np.float32), kernel[::-1, ::-1], mode="reflect")
    filtered_u8 = np.clip(np.rint(filtered_f), 0, 255).astype(np.uint8)
    return np.clip(filtered_u8.astype(np.int16) + offset, 0, 255).astype(np.uint8)


def run_step() -> dict:
    """ch02 Step 03 독립 실습을 실행하고 양방향 엠보싱 결합 통계 및 시각화 경로를 반환합니다."""
    seed_everything(42)

    # [1단계] 실데이터 로드 및 그레이스케일 변환
    pcb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    cv2 = get_cv2()
    if cv2 is not None:
        gray = cv2.cvtColor(pcb, cv2.COLOR_RGB2GRAY)
    else:
        gray = np.clip(0.299 * pcb[..., 0] + 0.587 * pcb[..., 1] + 0.114 * pcb[..., 2], 0, 255).astype(np.uint8)

    # [2단계] 좌하향(output1) 및 우하향(output2) 엠보싱 계산
    output1 = legacy_emboss_2d(gray, KERNEL1_BOTTOM_LEFT, offset=128)
    output2 = legacy_emboss_2d(gray, KERNEL2_BOTTOM_RIGHT, offset=128)

    # [3단계] 레거시 이중 루프 max()를 벡터화된 np.maximum()으로 결합
    output_max = np.maximum(output1, output2)

    # [4단계] 원본 vs 좌하향 vs 우하향 vs np.maximum 결합 4패널 시각화
    out_path = plot_and_show_panels(
        [
            {"title": "Original Gray", "image": gray, "cmap": "gray"},
            {"title": "Output1 (Bottom-Left +128)", "image": output1, "cmap": "gray"},
            {"title": "Output2 (Bottom-Right +128)", "image": output2, "cmap": "gray"},
            {"title": "Combined np.maximum", "image": output_max, "cmap": "gray"},
        ],
        out_name="ch02_step03_dual_embossing_max.png",
        suptitle="ch02 Step 03: Legacy Dual Embossing & np.maximum Fusion",
    )
    imshow_meta = show_image(
        "ch02 Step 03 - Dual Emboss Max",
        output_max,
        out_name="ch02_step03_emboss_max_only.png",
    )

    return {
        "step": "step03_legacy_dual_embossing_max",
        "feature": "Legacy embossings.py dual-direction filter2D + 128 and np.maximum fusion",
        "backend": backend_name(),
        "source_image": "data/raw_8bit/pcb_uneven_light.png",
        "output1_mean": round(float(output1.mean()), 2),
        "output2_mean": round(float(output2.mean()), 2),
        "combined_max_mean": round(float(output_max.mean()), 2),
        "combined_std": round(float(output_max.std()), 2),
        "max_dominance_over_out1_ratio": round(float(np.mean(output_max > output1)), 4),
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
        "imshow_saved_path": imshow_meta["saved_path"],
    }


if __name__ == "__main__":
    print_report("ch02 Step 03: Legacy Dual Embossing Max", run_step())

"""ch04 Step 02: torchvision.transforms.v2 스타일 함수형 TensorCompose NCHW 파이프라인.

[기능 목적]
실제 PCB 영상(`data/raw_8bit/pcb_uneven_light.png`, `HWC uint8`)을 배치(`NHWC`)로 구성한 뒤,
함수형 변환 파이프라인(`TensorCompose`)을 통해 `float32 [0, 1]` 스케일링 →
`NCHW` 축 전치 → ImageNet 채널별 평균/표준편차 정규화를 단계별로 수행하고
각 단계의 텐서 shape, dtype, 통계 변화 및 배치 벡터화 vs 루프 지연시간을 비교합니다.

[핵심 수식/원리]
1. 메모리 레이아웃 변환:
   NHWC `(B, H, W, C)` -> NCHW `(B, C, H, W)`  (PyTorch Conv2d 표준 입력 규격)
2. 채널별 표준화(Z-score Normalization):
   X_norm[:, c] = (X_01[:, c] - mean[c]) / std[c]
   ImageNet 통계: mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]

[01_beginner.py / 02_expert.py 와의 연결점]
- `01_beginner.py`의 단일/2장 NCHW 정규화 변환을 확장하고,
- `02_expert.py`의 `TensorCompose` 클래스와 배치 벡터화 성능 비교를 단계별 관찰용으로 분리했습니다.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np

from shared.cv_backend import plot_and_show_panels
from shared.dataset_hub import load_rgb_image
from shared.env_config import measure_latency, print_report, seed_everything


class TensorCompose:
    """torchvision.transforms.v2 스타일의 함수형 배치 텐서 파이프라인."""

    def __init__(self, ops: list[Callable[[np.ndarray], np.ndarray]]) -> None:
        self.ops = ops

    def __call__(self, batch: np.ndarray) -> np.ndarray:
        out = batch
        for op in self.ops:
            out = op(out)
        return out


def run_step(batch_size: int = 8) -> dict:
    """단계별 텐서 shape/통계 점검 및 벡터화 TensorCompose vs 루프 속도 비교."""
    seed_everything(42)

    # [1단계] 실제 8-bit PCB RGB 영상 로드 및 배치(NHWC, uint8) 조립
    rgb = load_rgb_image("data/raw_8bit/pcb_uneven_light.png")
    batch_nhwc = np.stack([rgb if i % 2 == 0 else rgb[:, ::-1, :] for i in range(batch_size)], axis=0)

    # [2단계] 단계별 개별 변환 정의 (브로드캐스팅을 위해 mean/std를 (1, 3, 1, 1)로 reshape)
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(1, 3, 1, 1)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(1, 3, 1, 1)

    op_to_float01 = lambda x: x.astype(np.float32) / 255.0
    op_to_nchw = lambda x: x.transpose(0, 3, 1, 2)
    op_normalize = lambda x: (x - mean) / std

    # [3단계] 중간 단계별 텐서 shape·dtype·범위 추적
    stage1_01 = op_to_float01(batch_nhwc)
    stage2_nchw = op_to_nchw(stage1_01)
    stage3_norm = op_normalize(stage2_nchw)

    # [4단계] 전체 TensorCompose 벡터화 실행 vs 샘플별 Python 루프 실행 시간 비교
    compose = TensorCompose([op_to_float01, op_to_nchw, op_normalize])
    with measure_latency() as t_batch:
        nchw_batch = compose(batch_nhwc)

    with measure_latency() as t_loop:
        loop_out = np.stack(
            [((img.astype(np.float32) / 255.0).transpose(2, 0, 1) - mean[0]) / std[0] for img in batch_nhwc],
            axis=0,
        )

    max_diff = float(np.max(np.abs(nchw_batch - loop_out)))
    channel_means = [round(float(nchw_batch[:, c].mean()), 4) for c in range(3)]
    channel_stds = [round(float(nchw_batch[:, c].std()), 4) for c in range(3)]

    # [5단계] NHWC 입력 배치, 정규화 채널 맵, 채널 평균 및 속도 비교 시각화 저장
    out_path = plot_and_show_panels(
        [
            {"title": "1. Input NHWC[0] uint8", "image": batch_nhwc[0]},
            {"title": "2. Flipped NHWC[1] uint8", "image": batch_nhwc[1]},
            {"title": "3. Norm Ch0 (R Z-score)", "image": stage3_norm[0, 0], "cmap": "coolwarm"},
            {"title": "4. Norm Ch1 (G Z-score)", "image": stage3_norm[0, 1], "cmap": "coolwarm"},
            {"title": "5. NCHW Channel Stds", "x": ["R", "G", "B"], "y": channel_stds, "kind": "bar"},
            {
                "title": "6. Batched vs Loop (ms)",
                "x": ["Compose", "Loop"],
                "y": [round(t_batch.elapsed_ms, 3), round(t_loop.elapsed_ms, 3)],
                "kind": "bar",
            },
        ],
        out_name="ch07_step02_tensor_compose.png",
        suptitle="ch07 Step 02: TensorCompose NHWC -> NCHW & ImageNet Z-score",
    )

    return {
        "step": "step02",
        "feature": "tensor_compose_nchw",
        "stages": {
            "input_nhwc_uint8": {
                "shape": list(batch_nhwc.shape),
                "dtype": str(batch_nhwc.dtype),
                "min_max": [int(batch_nhwc.min()), int(batch_nhwc.max())],
            },
            "scaled_01": {
                "shape": list(stage1_01.shape),
                "dtype": str(stage1_01.dtype),
                "min_max": [round(float(stage1_01.min()), 4), round(float(stage1_01.max()), 4)],
            },
            "transposed_nchw": {
                "shape": list(stage2_nchw.shape),
                "dtype": str(stage2_nchw.dtype),
            },
            "normalized_nchw": {
                "shape": list(stage3_norm.shape),
                "dtype": str(stage3_norm.dtype),
                "channel_means": channel_means,
                "channel_stds": channel_stds,
            },
        },
        "batch_vs_loop_max_diff": round(max_diff, 7),
        "latency_ms": {
            "tensor_compose_batched": round(t_batch.elapsed_ms, 3),
            "per_sample_loop": round(t_loop.elapsed_ms, 3),
        },
        "visual_output": str(out_path.relative_to(_REPO_ROOT)),
    }


if __name__ == "__main__":
    print_report("ch04 Step 02: TensorCompose NCHW Pipeline", run_step())

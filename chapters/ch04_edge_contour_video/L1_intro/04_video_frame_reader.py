# %% [markdown]
# # 04. 비디오 프레임 리더 (OpenCV VideoCapture)
# `conveyor_3s.mp4`의 메타데이터(FPS, 해상도, 총 프레임 수)를 조회하고 균일 간격으로
# 프레임을 샘플링하여 시퀀스 그리드 이미지로 저장합니다.

# %%
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np

# 저장소 루트를 찾아 sys.path에 추가해 공통 모듈(shared.*)을 임포트합니다.
_start = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd().resolve()
REPO_ROOT = next((p for p in (_start, *_start.parents) if (p / "shared").is_dir()), _start)
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples  # noqa: E402
from shared.viz_utils import save_comparison_grid  # noqa: E402

# %%
samples_dir = ensure_samples()
video_path = samples_dir / "conveyor_3s.mp4"
# VideoCapture 객체는 반드시 try/finally에서 cap.release()로 파일 핸들을 해제해야 합니다.
cap = cv2.VideoCapture(str(video_path))
if not cap.isOpened():
    raise RuntimeError(f"비디오 열기 실패: {video_path}")

try:
    fps = cap.get(cv2.CAP_PROP_FPS) or 15.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration_sec = total_frames / fps if fps > 0 else 0.0

    print(f"[video] {video_path.name}: {width}x{height}, {fps:.1f} fps, {total_frames} frames")
    print(f"[video] duration = {duration_sec:.2f} sec")

    # 균일 간격 6프레임 샘플링
    sample_indices = np.linspace(0, max(total_frames - 1, 0), 6, dtype=int).tolist()
    sampled_frames: list[np.ndarray] = []
    sampled_titles: list[str] = []

    frame_idx = 0
    target_set = set(sample_indices)
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if frame_idx in target_set:
            t_sec = frame_idx / fps
            sampled_frames.append(frame.copy())
            sampled_titles.append(f"Frame {frame_idx:02d} ({t_sec:.2f}s)")
        frame_idx += 1
finally:
    cap.release()

# %%
out_dir = OUTPUT_DIR / "ch04" / "l1_04_video_reader"
out_dir.mkdir(parents=True, exist_ok=True)
grid_path = save_comparison_grid(
    images=sampled_frames,
    titles=sampled_titles,
    out_path=out_dir / "video_keyframes_grid.png",
    suptitle="Ch04 L1-04: Uniformly Sampled Conveyor Video Frames",
    cols=3,
)
print(f"[done] 샘플링 프레임 {len(sampled_frames)}장 저장: {grid_path}")

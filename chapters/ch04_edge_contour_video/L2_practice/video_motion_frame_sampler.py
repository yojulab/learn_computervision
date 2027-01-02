"""L2 실습: 프레임 차분(Frame Diff) 기반 모션 키프레임 샘플러."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

# 스크립트 기준 3단계 상위(저장소 루트)를 sys.path에 추가해 shared 모듈을 임포트합니다.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.config import OUTPUT_DIR, ensure_samples  # noqa: E402
from shared.viz_utils import save_comparison_grid, save_image  # noqa: E402


def sample_motion_keyframes(
    video_path: Path,
    motion_ratio_threshold: float = 0.015,
    min_gap_frames: int = 5,
    max_samples: int = 6,
) -> tuple[list[dict[str, object]], list[np.ndarray]]:
    """연속 프레임의 차분 면적 비율이 임계값을 넘으면 키프레임으로 추출합니다."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"비디오 열기 실패: {video_path}")

    records: list[dict[str, object]] = []
    frames: list[np.ndarray] = []
    prev_gray: np.ndarray | None = None
    last_saved = -min_gap_frames
    fps = cap.get(cv2.CAP_PROP_FPS) or 15.0

    try:
        idx = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            # 블러 처리된 그레이스케일 프레임 간 절대 차분으로 움직임 픽셀 비율을 구합니다.
            gray = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (5, 5), 0)
            if prev_gray is None:
                motion_ratio = 1.0  # 첫 프레임은 기준 키프레임으로 저장
            else:
                diff = cv2.absdiff(prev_gray, gray)
                _, mask = cv2.threshold(diff, 20, 255, cv2.THRESH_BINARY)
                motion_ratio = float(np.count_nonzero(mask)) / mask.size

            should_save = (
                motion_ratio >= motion_ratio_threshold
                and (idx - last_saved) >= min_gap_frames
                and len(frames) < max_samples
            )
            if should_save:
                records.append(
                    {
                        "frame_idx": idx,
                        "timestamp_sec": round(idx / fps, 3),
                        "motion_ratio": round(motion_ratio, 4),
                    }
                )
                frames.append(frame.copy())
                last_saved = idx

            prev_gray = gray
            idx += 1
    finally:
        cap.release()

    return records, frames


def main() -> None:
    samples_dir = ensure_samples()
    video_path = samples_dir / "conveyor_3s.mp4"
    out_dir = OUTPUT_DIR / "ch04" / "l2_motion_keyframes"
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    records, frames = sample_motion_keyframes(video_path)
    titles: list[str] = []
    for rec, frame in zip(records, frames):
        fname = f"kf_{int(rec['frame_idx']):03d}.png"
        save_image(frame, frames_dir / fname)
        rec["file"] = fname
        titles.append(f"F{rec['frame_idx']} ({rec['motion_ratio']:.2%})")

    manifest = {
        "video": video_path.name,
        "selected_count": len(records),
        "keyframes": records,
    }
    manifest_path = out_dir / "motion_keyframes.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    save_comparison_grid(
        images=frames,
        titles=titles,
        out_path=out_dir / "motion_keyframes_grid.png",
        suptitle="Ch04 L2: Motion-based Keyframe Sampling",
        cols=3,
    )
    print(f"[motion_sampler] 선택 키프레임={len(records)}장, JSON={manifest_path}")


if __name__ == "__main__":
    main()

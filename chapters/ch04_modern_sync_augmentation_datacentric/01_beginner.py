"""ch04 Beginner: Simple MixUp augmentation & confidence triage gate."""

from __future__ import annotations

import numpy as np

from shared.env_config import print_report, seed_everything


def _mixup(x1: np.ndarray, x2: np.ndarray, y1: np.ndarray, y2: np.ndarray, lam: float = 0.6):
    return lam * x1 + (1.0 - lam) * x2, lam * y1 + (1.0 - lam) * y2


def run_beginner() -> dict:
    seed_everything(42)
    rng = np.random.default_rng(42)
    img_a = rng.random((32, 32, 3), dtype=np.float32)
    img_b = rng.random((32, 32, 3), dtype=np.float32)
    y_a = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    y_b = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    mixed, mixed_y = _mixup(img_a, img_b, y_a, y_b, lam=0.7)

    probs = np.array(
        [
            [0.95, 0.03, 0.02],
            [0.52, 0.40, 0.08],
            [0.88, 0.07, 0.05],
            [0.36, 0.34, 0.30],
        ],
        dtype=np.float32,
    )
    max_conf = probs.max(axis=1)
    auto_accept = int(np.sum(max_conf >= 0.85))
    human_review = int(len(probs) - auto_accept)

    return {
        "mode": "beginner",
        "mixed_shape": list(mixed.shape),
        "mixed_label_sum": round(float(mixed_y.sum()), 4),
        "auto_accept_count": auto_accept,
        "human_review_count": human_review,
    }


if __name__ == "__main__":
    print_report("ch04 Beginner", run_beginner())

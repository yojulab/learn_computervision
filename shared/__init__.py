"""Shared utilities for offline lecture repositories."""

from shared.cv_backend import backend_name, has_cv2, save_comparison_grid
from shared.dataset_hub import (
    ensure_lecture_dataset,
    load_hdr_16bit_image,
    load_json,
    load_jsonl,
    load_rgb_image,
)
from shared.env_config import (
    get_random_seed,
    is_offline_mode,
    load_lecture_env,
    measure_latency,
    print_report,
    seed_everything,
)

__all__ = [
    "backend_name",
    "ensure_lecture_dataset",
    "get_random_seed",
    "has_cv2",
    "is_offline_mode",
    "load_hdr_16bit_image",
    "load_json",
    "load_jsonl",
    "load_lecture_env",
    "load_rgb_image",
    "measure_latency",
    "print_report",
    "save_comparison_grid",
    "seed_everything",
]

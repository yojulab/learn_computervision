"""Environment, determinism, timing, and reporting helpers."""

from __future__ import annotations

import functools
import json
import os
import random
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable, Iterator, TypeVar

import numpy as np

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    load_dotenv = None

F = TypeVar("F", bound=Callable[..., Any])


def load_lecture_env() -> Path | None:
    """Auto-load the nearest .env file if python-dotenv is installed."""
    cwd = Path.cwd()
    candidates = [cwd / ".env", Path(__file__).resolve().parent.parent / ".env"]
    for path in candidates:
        if path.exists():
            if load_dotenv is not None:
                load_dotenv(dotenv_path=path, override=False)
            return path
    return None


def get_random_seed(default: int = 42) -> int:
    """Read RANDOM_SEED from environment with a safe fallback."""
    raw = os.getenv("RANDOM_SEED", str(default)).strip()
    try:
        return int(raw)
    except ValueError:
        return default


def is_offline_mode() -> bool:
    """Return True when offline fallback mode is enabled."""
    return os.getenv("LECTURE_OFFLINE_FALLBACK", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def seed_everything(seed: int = 42) -> int:
    """Set deterministic seeds for Python random and NumPy."""
    random.seed(seed)
    np.random.seed(seed)
    return seed


class _LatencyTracker:
    def __init__(self) -> None:
        self.start_ns: int = 0
        self.elapsed_ms: float = 0.0


@contextmanager
def measure_latency() -> Iterator[_LatencyTracker]:
    """Context manager measuring elapsed wall-clock latency in milliseconds."""
    tracker = _LatencyTracker()
    tracker.start_ns = time.perf_counter_ns()
    try:
        yield tracker
    finally:
        tracker.elapsed_ms = (time.perf_counter_ns() - tracker.start_ns) / 1_000_000.0


def timed(fn: F) -> F:
    """Decorator attaching last_latency_ms attribute to wrapped function."""

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        with measure_latency() as timer:
            result = fn(*args, **kwargs)
        wrapper.last_latency_ms = timer.elapsed_ms  # type: ignore[attr-defined]
        return result

    wrapper.last_latency_ms = 0.0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]


def print_report(title: str, data: dict[str, Any]) -> None:
    """Print a compact formatted JSON summary report."""
    print(f"\n=== {title} ===")
    print(json.dumps(data, ensure_ascii=False, indent=2, default=str))


load_lecture_env()

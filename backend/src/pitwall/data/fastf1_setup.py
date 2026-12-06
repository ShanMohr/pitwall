"""Process-wide FastF1 configuration (its HTTP cache is global state)."""

from __future__ import annotations

import threading
from pathlib import Path

import fastf1

_lock = threading.Lock()
_configured_at: Path | None = None


def configure_fastf1_cache(cache_dir: Path) -> None:
    """Enable FastF1's on-disk HTTP cache exactly once per process."""
    global _configured_at
    with _lock:
        if _configured_at is not None:
            return
        path = cache_dir / "fastf1"
        path.mkdir(parents=True, exist_ok=True)
        cache = fastf1.Cache
        if hasattr(cache, "configure"):  # FastF1 >= 3.10
            cache.configure(cache_dir=str(path))
        else:  # pragma: no cover - older FastF1
            cache.enable_cache(str(path))
        _configured_at = path


def fastf1_version() -> str:
    version: str = fastf1.__version__
    return version

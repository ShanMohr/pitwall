"""Processed-response cache.

Two tiers: a small in-memory LRU in front of JSON files on disk. FastF1 separately caches
raw HTTP responses, so this layer saves the *processing* cost and keeps memory low on
small hosts. Entries carry an optional expiry; ``None`` means the data is final.

Concurrent requests for the same key are serialised with a per-key lock so a slow
upstream load happens once, not once per waiting request.
"""

from __future__ import annotations

import hashlib
import json
import threading
from collections import OrderedDict
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

Clock = Callable[[], datetime]


def _default_clock() -> datetime:
    return datetime.now(UTC)


class KeyedLocks:
    def __init__(self) -> None:
        self._guard = threading.Lock()
        self._locks: dict[str, threading.Lock] = {}

    def get(self, key: str) -> threading.Lock:
        with self._guard:
            lock = self._locks.get(key)
            if lock is None:
                lock = self._locks[key] = threading.Lock()
            return lock


class ResponseCache:
    SCHEMA_VERSION = 1  # bump to invalidate every stored entry after a format change

    def __init__(
        self, directory: Path, *, memory_items: int = 128, clock: Clock = _default_clock
    ) -> None:
        self.directory = directory
        self.directory.mkdir(parents=True, exist_ok=True)
        self._memory: OrderedDict[str, tuple[datetime | None, Any]] = OrderedDict()
        self._memory_items = memory_items
        self._mem_lock = threading.Lock()
        self.clock = clock
        self.locks = KeyedLocks()

    def _path(self, key: str) -> Path:
        digest = hashlib.sha256(f"v{self.SCHEMA_VERSION}:{key}".encode()).hexdigest()
        return self.directory / f"{digest}.json"

    def _fresh(self, expires_at: datetime | None) -> bool:
        return expires_at is None or self.clock() < expires_at

    def get(self, key: str) -> Any | None:
        with self._mem_lock:
            hit = self._memory.get(key)
            if hit is not None:
                if self._fresh(hit[0]):
                    self._memory.move_to_end(key)
                    return hit[1]
                del self._memory[key]
        path = self._path(key)
        if not path.exists():
            return None
        try:
            stored = json.loads(path.read_text(encoding="utf-8"))
            expires = stored.get("expires_at")
            expires_at = datetime.fromisoformat(expires) if expires else None
        except (OSError, ValueError, KeyError):
            return None  # treat a corrupt entry as a miss; it will be overwritten
        if not self._fresh(expires_at):
            return None
        self._remember(key, expires_at, stored["payload"])
        return stored["payload"]

    def set(self, key: str, payload: Any, ttl: timedelta | None) -> None:
        expires_at = None if ttl is None else self.clock() + ttl
        body = {
            "key": key,
            "expires_at": expires_at.isoformat() if expires_at else None,
            "payload": payload,
        }
        path = self._path(key)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(body), encoding="utf-8")
        tmp.replace(path)  # atomic on POSIX: readers never see a half-written file
        self._remember(key, expires_at, payload)

    def _remember(self, key: str, expires_at: datetime | None, payload: Any) -> None:
        with self._mem_lock:
            self._memory[key] = (expires_at, payload)
            self._memory.move_to_end(key)
            while len(self._memory) > self._memory_items:
                self._memory.popitem(last=False)


def schedule_ttl(year: int, now: datetime) -> timedelta | None:
    """Past seasons are final; the current/future season's calendar can still change."""
    return None if year < now.year else timedelta(hours=6)


def results_ttl(session_start: datetime | None, now: datetime) -> timedelta | None:
    """Results can be amended after a session (penalties, appeals); treat as final after 7 days."""
    if session_start is None:
        return timedelta(minutes=10)
    age = now - session_start
    if age > timedelta(days=7):
        return None
    if age < timedelta(hours=6):
        return timedelta(minutes=10)
    return timedelta(hours=1)

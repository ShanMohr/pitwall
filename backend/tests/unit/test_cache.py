from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

from pitwall.cache import ResponseCache, results_ttl, schedule_ttl


class FakeClock:
    def __init__(self) -> None:
        self.now = datetime(2025, 6, 1, tzinfo=UTC)

    def __call__(self) -> datetime:
        return self.now


def test_set_and_get(tmp_path: Path) -> None:
    cache = ResponseCache(tmp_path)
    cache.set("k", {"a": 1}, ttl=None)
    assert cache.get("k") == {"a": 1}


def test_miss(tmp_path: Path) -> None:
    assert ResponseCache(tmp_path).get("missing") is None


def test_persists_across_instances(tmp_path: Path) -> None:
    ResponseCache(tmp_path).set("k", [1, 2], ttl=None)
    assert ResponseCache(tmp_path).get("k") == [1, 2]


def test_expiry(tmp_path: Path) -> None:
    clock = FakeClock()
    cache = ResponseCache(tmp_path, clock=clock)
    cache.set("k", "v", ttl=timedelta(minutes=10))
    clock.now += timedelta(minutes=9)
    assert cache.get("k") == "v"
    clock.now += timedelta(minutes=2)
    assert cache.get("k") is None
    assert ResponseCache(tmp_path, clock=clock).get("k") is None  # disk copy expired too


def test_corrupt_file_is_a_miss(tmp_path: Path) -> None:
    cache = ResponseCache(tmp_path)
    cache.set("k", "v", ttl=None)
    for f in tmp_path.glob("*.json"):
        f.write_text("{not json")
    assert ResponseCache(tmp_path).get("k") is None


def test_memory_lru_bound(tmp_path: Path) -> None:
    cache = ResponseCache(tmp_path, memory_items=2)
    for i in range(5):
        cache.set(str(i), i, ttl=None)
    assert len(cache._memory) == 2
    assert cache.get("0") == 0  # still served from disk


def test_schedule_ttl() -> None:
    now = datetime(2025, 6, 1, tzinfo=UTC)
    assert schedule_ttl(2024, now) is None
    assert schedule_ttl(2025, now) == timedelta(hours=6)


def test_results_ttl() -> None:
    now = datetime(2025, 6, 10, tzinfo=UTC)
    assert results_ttl(now - timedelta(days=8), now) is None
    assert results_ttl(now - timedelta(days=2), now) == timedelta(hours=1)
    assert results_ttl(now - timedelta(hours=1), now) == timedelta(minutes=10)
    assert results_ttl(None, now) == timedelta(minutes=10)

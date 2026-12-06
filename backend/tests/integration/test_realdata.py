"""Real-data checks against FastF1. Network required — skipped unless PITWALL_REALDATA=1.

Run via the manually-triggered "Real-data integration" GitHub Actions workflow (the
development workspace cannot reach F1's servers). Assertions use publicly known facts
so a pass genuinely demonstrates correct retrieval and transformation. Each session is
fetched once; FastF1's on-disk cache is restored between workflow runs.
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from pitwall.config import Settings
from pitwall.main import create_app

pytestmark = [
    pytest.mark.realdata,
    pytest.mark.skipif(os.environ.get("PITWALL_REALDATA") != "1", reason="set PITWALL_REALDATA=1"),
]


@pytest.fixture(scope="module")
def real() -> Iterator[TestClient]:
    cache = Path(os.environ.get("PITWALL_CACHE_DIR", ".cache/pitwall"))
    with TestClient(create_app(Settings(data_mode="open", cache_dir=cache))) as c:
        yield c


def test_meta_is_real(real: TestClient) -> None:
    meta = real.get("/api/v1/seasons").json()["meta"]
    assert meta["source"] == "open"
    assert meta["synthetic"] is False


def test_2024_schedule(real: TestClient) -> None:
    events = real.get("/api/v1/seasons/2024/events").json()["data"]
    assert len(events) == 24
    assert events[0]["name"] == "Bahrain Grand Prix"
    assert events[0]["telemetry_available"] is True


def test_2021_sprint_classified_as_sprint(real: TestClient) -> None:
    events = real.get("/api/v1/seasons/2021/events").json()["data"]
    british = next(e for e in events if e["name"] == "British Grand Prix")
    kinds = [s["kind"] for s in british["sessions"]]
    assert "sprint" in kinds


def test_2024_bahrain_qualifying_results(real: TestClient) -> None:
    """Jolpica-F1 classification, team colours from OpenF1."""
    body = real.get("/api/v1/seasons/2024/events/1/sessions/4/results").json()
    data = body["data"]
    assert data["data_provider"].startswith("Jolpica-F1")
    assert data["session"]["kind"] == "qualifying"
    assert len(data["results"]) == 20
    pole = data["results"][0]
    assert pole["abbreviation"] == "VER"
    assert pole["position"] == 1
    assert pole["q3_ms"] is not None
    assert 85_000 < pole["q3_ms"] < 95_000
    assert pole["team_color"] is not None


def test_2024_bahrain_race_results(real: TestClient) -> None:
    data = real.get("/api/v1/seasons/2024/events/1/sessions/5/results").json()["data"]
    winner = data["results"][0]
    assert winner["abbreviation"] == "VER"
    assert winner["points"] >= 25  # 25 for the win (+1 fastest lap in 2024)
    assert winner["laps"] == 57
    assert winner["time_ms"] is not None
    assert data["results"][1]["abbreviation"] == "PER"


def test_2024_bahrain_practice_from_openf1(real: TestClient) -> None:
    data = real.get("/api/v1/seasons/2024/events/1/sessions/1/results").json()["data"]
    assert data["data_provider"] == "OpenF1"
    assert data["session"]["kind"] == "practice"
    assert len(data["results"]) >= 20
    leader = data["results"][0]
    assert leader["best_lap_ms"] is not None
    assert 85_000 < leader["best_lap_ms"] < 100_000
    assert all(r["team_color"] for r in data["results"])


def test_pre_2023_practice_is_reported_unavailable(real: TestClient) -> None:
    r = real.get("/api/v1/seasons/2022/events/1/sessions/1/results")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "DATA_UNAVAILABLE"

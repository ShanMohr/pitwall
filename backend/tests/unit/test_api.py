from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from fastapi.testclient import TestClient

from pitwall.config import Settings
from pitwall.main import create_app
from tests.conftest import CountingProvider


def test_health(client: TestClient) -> None:
    body = client.get("/api/v1/health").json()
    assert body["status"] == "ok"
    assert body["data_mode"] == "synthetic"


def test_every_payload_is_labelled_synthetic(client: TestClient) -> None:
    for url in [
        "/api/v1/seasons",
        "/api/v1/seasons/2099/events",
        "/api/v1/seasons/2099/events/1",
        "/api/v1/seasons/2099/events/1/sessions/5/results",
    ]:
        meta = client.get(url).json()["meta"]
        assert meta["source"] == "synthetic", url
        assert meta["synthetic"] is True, url
        assert "SYNTHETIC" in meta["attribution"], url


def test_seasons(client: TestClient) -> None:
    assert client.get("/api/v1/seasons").json()["data"] == [
        {"year": 2099, "telemetry_available": True}
    ]


def test_results_shape(client: TestClient) -> None:
    data = client.get("/api/v1/seasons/2099/events/2/sessions/3/results").json()["data"]
    assert data["session"]["kind"] == "sprint"
    assert data["results"][0]["points"] == 8.0
    assert set(data["results"][0]) >= {"abbreviation", "team_color", "time_ms", "q1_ms"}


def test_unknown_season(client: TestClient) -> None:
    r = client.get("/api/v1/seasons/2020/events")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "SEASON_OUT_OF_RANGE"


def test_unknown_round(client: TestClient) -> None:
    r = client.get("/api/v1/seasons/2099/events/9")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "EVENT_NOT_FOUND"


def test_unknown_session(client: TestClient) -> None:
    # Path validation: session numbers are 1..5
    assert client.get("/api/v1/seasons/2099/events/1/sessions/6/results").status_code == 422


def test_session_not_started(settings: Settings, provider: CountingProvider) -> None:
    early = datetime(2099, 3, 6, 12, 0, tzinfo=UTC)
    with TestClient(create_app(settings, provider=provider, clock=lambda: early)) as c:
        r = c.get("/api/v1/seasons/2099/events/1/sessions/5/results")
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "SESSION_NOT_STARTED"
    assert not any(kind == "results" for kind, _ in provider.calls)  # no upstream request made


def test_repeat_requests_hit_cache(client: TestClient, provider: CountingProvider) -> None:
    for _ in range(3):
        assert client.get("/api/v1/seasons/2099/events/1/sessions/4/results").status_code == 200
    assert [k for k, _ in provider.calls].count("results") == 1
    assert [k for k, _ in provider.calls].count("schedule") == 1


def test_cache_survives_restart(tmp_path: Path) -> None:
    settings = Settings(data_mode="synthetic", cache_dir=tmp_path)
    from pitwall.data.synthetic import SYNTHETIC_NOW

    first, second = CountingProvider(), CountingProvider()
    with TestClient(create_app(settings, provider=first, clock=lambda: SYNTHETIC_NOW)) as c:
        c.get("/api/v1/seasons/2099/events/1/sessions/4/results")
    with TestClient(create_app(settings, provider=second, clock=lambda: SYNTHETIC_NOW)) as c:
        c.get("/api/v1/seasons/2099/events/1/sessions/4/results")
    assert second.calls == []


def test_cors_allows_configured_origin(client: TestClient) -> None:
    r = client.get("/api/v1/health", headers={"Origin": "http://localhost:5173"})
    assert r.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_openapi_documents_error_codes(client: TestClient) -> None:
    spec = client.get("/openapi.json").json()
    op = spec["paths"]["/api/v1/seasons/{year}/events/{round}/sessions/{session}/results"]["get"]
    assert {"404", "409", "502", "503"} <= set(op["responses"])

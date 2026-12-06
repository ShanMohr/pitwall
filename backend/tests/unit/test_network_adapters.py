"""HTTP behaviour of the OpenF1 client and routing in the open-data provider.

No network: HTTP calls are replaced with in-process fakes returning SYNTHETIC payloads.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
import pytest
import requests

from pitwall.cache import ResponseCache
from pitwall.data import jolpica
from pitwall.data import open_provider as op
from pitwall.data.errors import DataUnavailable, UpstreamRateLimited, UpstreamUnavailable
from pitwall.data.frames import PROVIDER_ATTR, results_frame
from pitwall.data.openf1 import OpenF1Client
from pitwall.models import SessionKind, SessionSummary


class FakeResponse:
    def __init__(self, status: int, payload: Any) -> None:
        self.status_code = status
        self._payload = payload

    def json(self) -> Any:
        return self._payload


class FakeHTTP:
    def __init__(self, routes: dict[str, FakeResponse | Exception]) -> None:
        self.routes = routes
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def get(self, url: str, params: dict[str, Any], timeout: float) -> FakeResponse:
        endpoint = url.rsplit("/", 1)[-1]
        self.calls.append((endpoint, params))
        result = self.routes[endpoint]
        if isinstance(result, Exception):
            raise result
        return result


def client_with(tmp_path: Path, routes: dict[str, FakeResponse | Exception]) -> OpenF1Client:
    client = OpenF1Client(ResponseCache(tmp_path))
    client.http = FakeHTTP(routes)  # type: ignore[assignment]
    return client


START = datetime(2099, 3, 6, 11, 30, tzinfo=UTC)
SESSIONS = [{"session_key": 7, "date_start": "2099-03-06T11:30:00+00:00"}]
RESULTS = [{"position": 1, "driver_number": 1, "duration": 90.0, "number_of_laps": 20}]
DRIVERS = [{"driver_number": 1, "name_acronym": "SYA", "team_colour": "8A93A6"}]


class TestOpenF1Client:
    def test_caches_responses(self, tmp_path: Path) -> None:
        client = client_with(tmp_path, {"sessions": FakeResponse(200, SESSIONS)})
        assert client.get("sessions", None, year=2099) == SESSIONS
        assert client.get("sessions", None, year=2099) == SESSIONS
        assert len(client.http.calls) == 1  # type: ignore[attr-defined]

    @pytest.mark.parametrize(
        ("response", "error"),
        [
            (FakeResponse(429, []), UpstreamRateLimited),
            (FakeResponse(500, []), UpstreamUnavailable),
            (FakeResponse(404, []), DataUnavailable),
            (FakeResponse(200, {"detail": "unexpected"}), UpstreamUnavailable),
            (requests.ConnectionError("down"), UpstreamUnavailable),
        ],
    )
    def test_errors(
        self, tmp_path: Path, response: FakeResponse | Exception, error: type[Exception]
    ) -> None:
        client = client_with(tmp_path, {"sessions": response})
        with pytest.raises(error):
            client.get("sessions", None, year=2099)

    def test_session_results(self, tmp_path: Path) -> None:
        client = client_with(
            tmp_path,
            {
                "sessions": FakeResponse(200, SESSIONS),
                "session_result": FakeResponse(200, RESULTS),
                "drivers": FakeResponse(200, DRIVERS),
            },
        )
        frame = client.session_results(2099, SessionKind.PRACTICE, START, final=True)
        assert frame.loc[0, "Abbreviation"] == "SYA"
        assert ("session_result", {"session_key": 7}) in client.http.calls  # type: ignore[attr-defined]

    def test_empty_results_are_unavailable(self, tmp_path: Path) -> None:
        client = client_with(
            tmp_path,
            {"sessions": FakeResponse(200, SESSIONS), "session_result": FakeResponse(200, [])},
        )
        with pytest.raises(DataUnavailable):
            client.session_results(2099, SessionKind.PRACTICE, START, final=True)

    def test_pre_2023_never_calls_network(self, tmp_path: Path) -> None:
        client = client_with(tmp_path, {})
        with pytest.raises(DataUnavailable, match="F1TV"):
            client.session_results(2022, SessionKind.PRACTICE, START, final=True)
        assert client.http.calls == []  # type: ignore[attr-defined]


def _session(kind: SessionKind, name: str) -> SessionSummary:
    return SessionSummary(number=1, name=name, kind=kind, start_utc=START, has_started=True)


class TestOpenProviderRouting:
    @pytest.fixture
    def provider(self, tmp_path: Path) -> op.OpenDataProvider:
        p = op.OpenDataProvider(tmp_path, ResponseCache(tmp_path / "r"))
        p.openf1 = client_with(
            tmp_path / "o",
            {
                "sessions": FakeResponse(200, SESSIONS),
                "session_result": FakeResponse(200, RESULTS),
                "drivers": FakeResponse(200, DRIVERS),
            },
        )
        return p

    def test_race_uses_jolpica_and_openf1_colours(
        self, provider: op.OpenDataProvider, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def fake_jolpica(year: int, rnd: int, kind: SessionKind) -> pd.DataFrame:
            return results_frame([{"DriverNumber": "1", "Position": 1}], "Jolpica-F1")

        monkeypatch.setattr(jolpica, "fetch_jolpica_results", fake_jolpica)
        frame = provider.session_results(2099, 1, _session(SessionKind.RACE, "Race"), final=True)
        assert frame.loc[0, "TeamColor"] == "8A93A6"
        assert frame.attrs[PROVIDER_ATTR] == "Jolpica-F1 + OpenF1 (team colours)"

    def test_colour_failure_keeps_classification(
        self, provider: op.OpenDataProvider, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(
            jolpica,
            "fetch_jolpica_results",
            lambda *a: results_frame([{"DriverNumber": "1"}], "Jolpica-F1"),
        )
        provider.openf1 = client_with(
            Path(provider.openf1.cache.directory) / "x", {"sessions": FakeResponse(503, [])}
        )
        frame = provider.session_results(2099, 1, _session(SessionKind.RACE, "Race"), final=True)
        assert frame.attrs[PROVIDER_ATTR] == "Jolpica-F1"

    def test_practice_uses_openf1(self, provider: op.OpenDataProvider) -> None:
        frame = provider.session_results(
            2099, 1, _session(SessionKind.PRACTICE, "Practice 1"), final=True
        )
        assert frame.attrs[PROVIDER_ATTR] == "OpenF1"

    def test_unknown_session_kind(self, provider: op.OpenDataProvider) -> None:
        with pytest.raises(DataUnavailable):
            provider.session_results(
                2099, 1, _session(SessionKind.UNKNOWN, "Shakedown"), final=True
            )

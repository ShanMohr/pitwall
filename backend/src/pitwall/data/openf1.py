"""OpenF1 (https://openf1.org) client.

Historical data from 2023 onward is free and needs no account. OpenF1 is unofficial and
not associated with Formula 1. Used here for practice and sprint-qualifying
classifications (Jolpica-F1 has neither) and team colours; telemetry follows in v0.2.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from pitwall import __version__
from pitwall.cache import ResponseCache
from pitwall.data.errors import DataUnavailable, UpstreamRateLimited, UpstreamUnavailable
from pitwall.data.frames import results_frame, seconds_to_timedelta
from pitwall.data.transform import normalise_hex, to_utc
from pitwall.models import SessionKind

PROVIDER = "OpenF1"
BASE_URL = "https://api.openf1.org/v1"
FIRST_SEASON = 2023
# A schedule start and an OpenF1 start for the same session should agree to the minute;
# the tolerance only absorbs late schedule changes (e.g. delayed sessions).
MATCH_TOLERANCE = timedelta(hours=3)

Json = list[dict[str, Any]]


def match_session_key(sessions: Json, start_utc: datetime) -> int:
    """Pick the OpenF1 session whose start is closest to the schedule's start time."""
    best: tuple[timedelta, int] | None = None
    for s in sessions:
        start = to_utc(s.get("date_start"))
        key = s.get("session_key")
        if start is None or not isinstance(key, int) or s.get("is_cancelled") is True:
            continue
        delta = abs(start - start_utc)
        if delta <= MATCH_TOLERANCE and (best is None or delta < best[0]):
            best = (delta, key)
    if best is None:
        raise DataUnavailable("OpenF1 has no matching session for this schedule entry.")
    return best[1]


def _status(r: dict[str, Any]) -> tuple[str, str]:
    """Return (status text, FastF1-style classified position code)."""
    if r.get("dsq"):
        return "Disqualified", "D"
    if r.get("dns"):
        return "Did not start", "W"
    if r.get("dnf"):
        return "Did not finish", "R"
    pos = r.get("position")
    return "", str(pos) if isinstance(pos, int) else "N"


def frame_from_openf1(results: Json, drivers: Json, kind: SessionKind) -> Any:
    by_number = {d.get("driver_number"): d for d in drivers}
    rows: list[dict[str, object]] = []
    for r in results:
        number = r.get("driver_number")
        d = by_number.get(number, {})
        status, classified = _status(r)
        row: dict[str, object] = {
            "DriverNumber": str(number) if number is not None else "",
            "BroadcastName": d.get("broadcast_name") or "",
            "Abbreviation": d.get("name_acronym") or "",
            "TeamName": d.get("team_name") or "",
            "TeamColor": normalise_hex(d.get("team_colour")) or "",
            "FirstName": d.get("first_name") or "",
            "LastName": d.get("last_name") or "",
            "FullName": d.get("full_name") or "",
            "Position": r.get("position"),
            "ClassifiedPosition": classified,
            "Status": status,
            "Laps": r.get("number_of_laps"),
        }
        duration = r.get("duration")
        if kind in (SessionKind.QUALIFYING, SessionKind.SPRINT_QUALIFYING) and isinstance(
            duration, list
        ):
            q = [*duration, None, None, None][:3]
            row.update(
                Q1=seconds_to_timedelta(q[0]),
                Q2=seconds_to_timedelta(q[1]),
                Q3=seconds_to_timedelta(q[2]),
            )
        elif kind is SessionKind.PRACTICE:
            row["BestLapTime"] = seconds_to_timedelta(duration)
        rows.append(row)
    return results_frame(rows, PROVIDER)


class OpenF1Client:
    def __init__(self, cache: ResponseCache, *, base_url: str = BASE_URL) -> None:
        self.cache = cache
        self.base_url = base_url
        self.http = requests.Session()
        self.http.headers["User-Agent"] = (
            f"PITWALL/{__version__} (+https://github.com/ShanMohr/pitwall)"
        )
        retry = Retry(total=3, backoff_factor=1.0, status_forcelist=(500, 502, 503, 504))
        self.http.mount("https://", HTTPAdapter(max_retries=retry))

    def get(self, endpoint: str, ttl: timedelta | None, **params: str | int) -> Json:
        key = f"openf1:{endpoint}:" + "&".join(f"{k}={v}" for k, v in sorted(params.items()))
        cached = self.cache.get(key)
        if cached is not None:
            result: Json = cached
            return result
        try:
            resp = self.http.get(f"{self.base_url}/{endpoint}", params=params, timeout=20)
        except requests.RequestException as exc:
            raise UpstreamUnavailable("Could not reach OpenF1.") from exc
        if resp.status_code == 429:
            raise UpstreamRateLimited("OpenF1 rate limit reached; try again shortly.")
        if resp.status_code == 404:
            raise DataUnavailable("OpenF1 has no data for this request.")
        if resp.status_code >= 400:
            raise UpstreamUnavailable(f"OpenF1 returned HTTP {resp.status_code}.")
        data = resp.json()
        if not isinstance(data, list):
            raise UpstreamUnavailable("Unexpected response from OpenF1.")
        self.cache.set(key, data, ttl)
        return data

    def session_results(
        self, year: int, kind: SessionKind, start_utc: datetime, final: bool
    ) -> Any:
        if year < FIRST_SEASON:
            raise DataUnavailable(
                f"Free OpenF1 data starts in {FIRST_SEASON}; earlier practice and "
                "sprint-qualifying classifications need local F1TV mode."
            )
        ttl = None if final else timedelta(minutes=30)
        sessions = self.get("sessions", ttl, year=year)
        key = match_session_key(sessions, start_utc)
        results = self.get("session_result", ttl, session_key=key)
        if not results:
            raise DataUnavailable("OpenF1 has not published results for this session.")
        drivers = self.get("drivers", ttl, session_key=key)
        return frame_from_openf1(results, drivers, kind)

"""Free, account-free data: FastF1 schedule + Jolpica-F1 classifications + OpenF1.

Routing for session results:

=========================  ==================  =========================================
Session kind               Source              Coverage
=========================  ==================  =========================================
Race, Sprint, Qualifying   Jolpica-F1          all supported seasons
Practice, Sprint quali.    OpenF1              2023 onward
=========================  ==================  =========================================

Team colours come from OpenF1 (2023 onward). Earlier seasons have none in the free
sources, so they are returned as ``null`` and the UI assigns its own palette.
"""

from __future__ import annotations

import logging
from datetime import timedelta
from pathlib import Path

import pandas as pd

from pitwall.cache import ResponseCache
from pitwall.data import jolpica, openf1
from pitwall.data.errors import DataUnavailable, PitwallError
from pitwall.data.fastf1_setup import configure_fastf1_cache, fastf1_version
from pitwall.data.frames import PROVIDER_ATTR
from pitwall.data.schedule import fetch_schedule
from pitwall.data.transform import normalise_hex
from pitwall.models import DataSource, SessionKind, SessionSummary

log = logging.getLogger(__name__)


def apply_team_colours(frame: pd.DataFrame, drivers: openf1.Json) -> pd.DataFrame:
    colours = {str(d.get("driver_number")): normalise_hex(d.get("team_colour")) for d in drivers}
    out = frame.copy()
    out["TeamColor"] = [
        colours.get(str(num)) or existing
        for num, existing in zip(out["DriverNumber"], out["TeamColor"], strict=True)
    ]
    out.attrs = frame.attrs
    return out


class OpenDataProvider:
    source = DataSource.OPEN
    telemetry_min_season = openf1.FIRST_SEASON

    def __init__(self, cache_dir: Path, cache: ResponseCache) -> None:
        configure_fastf1_cache(cache_dir)
        self.version: str | None = fastf1_version()
        self.openf1 = openf1.OpenF1Client(cache)

    def seasons(self, min_season: int, current_year: int) -> list[int]:
        return list(range(min_season, current_year + 1))

    def event_schedule(self, year: int) -> pd.DataFrame:
        return fetch_schedule(year)

    def session_results(
        self, year: int, round_number: int, session: SessionSummary, *, final: bool
    ) -> pd.DataFrame:
        if session.kind in jolpica.SUPPORTED:
            frame = jolpica.fetch_jolpica_results(year, round_number, session.kind)
            if year >= openf1.FIRST_SEASON and session.start_utc is not None:
                frame = self._with_colours(frame, year, session, final)
            return frame
        if session.kind in (SessionKind.PRACTICE, SessionKind.SPRINT_QUALIFYING):
            if session.start_utc is None:
                raise DataUnavailable("Session start time unknown; cannot match OpenF1.")
            result: pd.DataFrame = self.openf1.session_results(
                year, session.kind, session.start_utc, final
            )
            return result
        raise DataUnavailable(f"No free source publishes '{session.name}' results.")

    def _with_colours(
        self, frame: pd.DataFrame, year: int, session: SessionSummary, final: bool
    ) -> pd.DataFrame:
        """Best effort: a colour lookup failure must never fail the classification."""
        assert session.start_utc is not None
        try:
            ttl = None if final else timedelta(minutes=30)
            sessions = self.openf1.get("sessions", ttl, year=year)
            key = openf1.match_session_key(sessions, session.start_utc)
            drivers = self.openf1.get("drivers", ttl, session_key=key)
        except PitwallError as exc:
            log.info("Team colours unavailable: %s", exc.message)
            return frame
        out = apply_team_colours(frame, drivers)
        out.attrs[PROVIDER_ATTR] = f"{jolpica.PROVIDER} + {openf1.PROVIDER} (team colours)"
        return out

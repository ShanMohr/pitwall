"""Application service: validation, caching policy and provenance on top of a provider."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from pydantic import TypeAdapter

from pitwall.cache import ResponseCache, results_ttl, schedule_ttl
from pitwall.data.errors import EventNotFound, SeasonOutOfRange, SessionNotFound, SessionNotStarted
from pitwall.data.frames import PROVIDER_ATTR
from pitwall.data.provider import DataProvider
from pitwall.data.transform import events_from_schedule, results_from_frame
from pitwall.models import (
    DataSource,
    EventSummary,
    Meta,
    Season,
    SessionResults,
    SessionSummary,
)

_DISCLAIMER = (
    "PITWALL is unofficial and not affiliated with Formula 1, the FIA or any team. "
    "F1 data © Formula One World Championship Ltd."
)
ATTRIBUTION = {
    DataSource.OPEN: "Data via FastF1 (schedule), Jolpica-F1 and OpenF1. " + _DISCLAIMER,
    DataSource.F1TV: "Data via FastF1 from the F1 live-timing service. " + _DISCLAIMER,
}
ATTRIBUTION_SYNTHETIC = (
    "SYNTHETIC DATA — generated for demonstration and testing; not real F1 data."
)

_events_adapter = TypeAdapter(list[EventSummary])


class PitwallService:
    def __init__(
        self,
        provider: DataProvider,
        cache: ResponseCache,
        *,
        min_season: int,
        clock: Callable[[], datetime],
    ) -> None:
        self.provider = provider
        self.cache = cache
        self.min_season = min_season
        self.clock = clock

    # -- provenance -------------------------------------------------------------------
    def meta(self) -> Meta:
        synthetic = self.provider.source is DataSource.SYNTHETIC
        return Meta(
            source=self.provider.source,
            synthetic=synthetic,
            generated_at=self.clock(),
            fastf1_version=self.provider.version,
            attribution=ATTRIBUTION_SYNTHETIC if synthetic else ATTRIBUTION[self.provider.source],
        )

    # -- queries ----------------------------------------------------------------------
    def seasons(self) -> list[Season]:
        years = self.provider.seasons(self.min_season, self.clock().year)
        tmin = self.provider.telemetry_min_season
        return [Season(year=y, telemetry_available=y >= tmin) for y in reversed(years)]

    def _check_season(self, year: int) -> None:
        if year not in self.provider.seasons(self.min_season, self.clock().year):
            raise SeasonOutOfRange(
                f"Season {year} is outside the supported range for this data source."
            )

    def events(self, year: int) -> list[EventSummary]:
        self._check_season(year)
        key = f"{self.provider.source}:schedule:{year}"
        with self.cache.locks.get(key):
            cached = self.cache.get(key)
            if cached is None:
                frame = self.provider.event_schedule(year)
                now = self.clock()
                events = events_from_schedule(
                    frame, year, now, telemetry_min_season=self.provider.telemetry_min_season
                )
                # `has_started` is time-dependent, so cache the source rows' derived models but
                # recompute the flag on read below.
                cached = _events_adapter.dump_python(events, mode="json")
                self.cache.set(key, cached, schedule_ttl(year, now))
        return self._refresh_started(_events_adapter.validate_python(cached))

    def _refresh_started(self, events: list[EventSummary]) -> list[EventSummary]:
        now = self.clock()
        return [
            e.model_copy(
                update={
                    "sessions": [
                        s.model_copy(
                            update={"has_started": s.start_utc is not None and s.start_utc <= now}
                        )
                        for s in e.sessions
                    ]
                }
            )
            for e in events
        ]

    def event(self, year: int, round_number: int) -> EventSummary:
        for e in self.events(year):
            if e.round == round_number:
                return e
        raise EventNotFound(f"Season {year} has no round {round_number}.")

    def session(self, year: int, round_number: int, session_number: int) -> SessionSummary:
        event = self.event(year, round_number)
        for s in event.sessions:
            if s.number == session_number:
                return s
        raise SessionNotFound(f"{event.name} has no session {session_number}.")

    def session_results(self, year: int, round_number: int, session_number: int) -> SessionResults:
        event = self.event(year, round_number)
        session = self.session(year, round_number, session_number)
        if not session.has_started:
            raise SessionNotStarted(f"{event.name} — {session.name} has not taken place yet.")
        key = f"{self.provider.source}:results:{year}:{round_number}:{session_number}"
        with self.cache.locks.get(key):
            cached = self.cache.get(key)
            if cached is None:
                ttl = results_ttl(session.start_utc, self.clock())
                frame = self.provider.session_results(
                    year, round_number, session, final=ttl is None
                )
                model = SessionResults(
                    year=year,
                    round=round_number,
                    event_name=event.name,
                    session=session,
                    data_provider=str(frame.attrs.get(PROVIDER_ATTR, self.provider.source)),
                    results=results_from_frame(frame),
                )
                cached = model.model_dump(mode="json")
                self.cache.set(key, cached, ttl)
        return SessionResults.model_validate(cached)

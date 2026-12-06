"""Pure conversions from FastF1-shaped DataFrames into API models.

Both the FastF1 provider and the synthetic provider produce DataFrames with FastF1's
column schema, so every conversion rule here is exercised by the test-suite without
network access.
"""

from __future__ import annotations

import math
from datetime import UTC, datetime
from typing import Any

import pandas as pd

from pitwall.data.sessions import classify_session
from pitwall.models import DriverResult, EventSummary, SessionSummary


def is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == "" or value.strip().lower() == "nan"
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def to_ms(value: Any) -> int | None:
    """Convert a timedelta-like value to whole milliseconds (rounded half-to-even)."""
    if is_missing(value):
        return None
    td = pd.Timedelta(value)
    nanoseconds: int = td.value
    return round(nanoseconds / 1_000_000)


def to_int(value: Any) -> int | None:
    if is_missing(value):
        return None
    f = float(value)
    if math.isnan(f):
        return None
    return round(f)


def to_float(value: Any) -> float | None:
    if is_missing(value):
        return None
    return float(value)


def to_str(value: Any) -> str | None:
    if is_missing(value):
        return None
    return str(value).strip()


def to_utc(value: Any) -> datetime | None:
    """FastF1 ``*DateUtc`` columns are naive datetimes in UTC; make them timezone-aware."""
    if is_missing(value):
        return None
    ts = pd.Timestamp(value)
    ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")
    result: datetime = ts.to_pydatetime()
    return result


def normalise_hex(value: Any) -> str | None:
    s = to_str(value)
    if s is None:
        return None
    s = s.lstrip("#")
    if len(s) == 6 and all(c in "0123456789abcdefABCDEF" for c in s):
        return s.upper()
    return None


def sessions_from_row(row: pd.Series, now: datetime) -> list[SessionSummary]:
    names: list[tuple[int, str, datetime | None]] = []
    for i in range(1, 6):
        name = to_str(row.get(f"Session{i}"))
        if name is None:
            continue
        names.append((i, name, to_utc(row.get(f"Session{i}DateUtc"))))
    all_names = [n for _, n, _ in names]
    return [
        SessionSummary(
            number=i,
            name=name,
            kind=classify_session(name, all_names),
            start_utc=start,
            has_started=start is not None and start <= now,
        )
        for i, name, start in names
    ]


def events_from_schedule(
    schedule: pd.DataFrame, year: int, now: datetime, *, telemetry_min_season: int
) -> list[EventSummary]:
    events: list[EventSummary] = []
    for _, row in schedule.iterrows():
        rnd = to_int(row.get("RoundNumber"))
        if rnd is None or rnd < 1:  # round 0 = pre-season testing; excluded in v0.x
            continue
        events.append(
            EventSummary(
                round=rnd,
                name=to_str(row.get("EventName")) or f"Round {rnd}",
                official_name=to_str(row.get("OfficialEventName")) or "",
                country=to_str(row.get("Country")) or "",
                location=to_str(row.get("Location")) or "",
                event_format=to_str(row.get("EventFormat")) or "",
                date_utc=to_utc(row.get("EventDate")),
                telemetry_available=year >= telemetry_min_season
                and bool(row.get("F1ApiSupport", False)),
                sessions=sessions_from_row(row, now),
            )
        )
    events.sort(key=lambda e: e.round)
    return events


def results_from_frame(results: pd.DataFrame) -> list[DriverResult]:
    out: list[DriverResult] = []
    for _, row in results.iterrows():
        out.append(
            DriverResult(
                driver_number=to_str(row.get("DriverNumber")) or "",
                abbreviation=to_str(row.get("Abbreviation")) or "",
                full_name=to_str(row.get("FullName")) or "",
                team_name=to_str(row.get("TeamName")) or "",
                team_color=normalise_hex(row.get("TeamColor")),
                country_code=to_str(row.get("CountryCode")),
                position=to_int(row.get("Position")),
                classified_position=to_str(row.get("ClassifiedPosition")),
                grid_position=to_int(row.get("GridPosition")),
                status=to_str(row.get("Status")),
                points=to_float(row.get("Points")),
                laps=to_int(row.get("Laps")),
                q1_ms=to_ms(row.get("Q1")),
                q2_ms=to_ms(row.get("Q2")),
                q3_ms=to_ms(row.get("Q3")),
                time_ms=to_ms(row.get("Time")),
                best_lap_ms=to_ms(row.get("BestLapTime")),
            )
        )
    # Classified drivers first by position, then unclassified in published order.
    big = 10_000
    return sorted(out, key=lambda r: r.position if r.position is not None else big)


def utcnow() -> datetime:
    return datetime.now(UTC)

"""SYNTHETIC data provider — not real Formula 1 data.

Used by the automated tests and by offline/demo mode. Everything here is invented:
the season (2099), the events, the circuits, the drivers and the teams. Responses built
from this provider carry ``meta.synthetic = true`` and the UI labels them prominently.

Values are deterministic (seeded) so tests are reproducible, and shaped exactly like
FastF1's DataFrames so the same transformation code runs for real and synthetic data.
"""

from __future__ import annotations

from datetime import UTC, datetime

import numpy as np
import pandas as pd

from pitwall.data.errors import EventNotFound, SeasonOutOfRange, SessionNotFound
from pitwall.data.frames import PROVIDER_ATTR, RESULT_COLUMNS
from pitwall.models import DataSource, SessionSummary

SYNTHETIC_SEASON = 2099
# The synthetic calendar's "current time": after every synthetic session.
SYNTHETIC_NOW = datetime(2100, 1, 1, tzinfo=UTC)

DRIVERS = [
    # number, abbreviation, full name, team, colour (hex), country
    ("01", "SYA", "Synthetic Driver A", "Graphite Demo Team", "8A93A6", "XSY"),
    ("02", "SYB", "Synthetic Driver B", "Graphite Demo Team", "8A93A6", "XSY"),
    ("03", "SYC", "Synthetic Driver C", "Cobalt Demo Team", "3D7BFF", "XSY"),
    ("04", "SYD", "Synthetic Driver D", "Cobalt Demo Team", "3D7BFF", "XSY"),
    ("05", "SYE", "Synthetic Driver E", "Amber Demo Team", "FFB020", "XSY"),
    ("06", "SYF", "Synthetic Driver F", "Amber Demo Team", "FFB020", "XSY"),
]

_CONVENTIONAL = ["Practice 1", "Practice 2", "Practice 3", "Qualifying", "Race"]
_SPRINT = ["Practice 1", "Sprint Qualifying", "Sprint", "Qualifying", "Race"]

EVENTS = [
    # round, name, location, format, sessions, first-session date
    (
        1,
        "Synthetic Grand Prix Alpha",
        "Demo Circuit North",
        "conventional",
        _CONVENTIONAL,
        datetime(2099, 3, 6, 11, 30),
    ),
    (
        2,
        "Synthetic Grand Prix Beta",
        "Demo Circuit South",
        "sprint_qualifying",
        _SPRINT,
        datetime(2099, 3, 20, 10, 30),
    ),
]

RACE_POINTS = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]
SPRINT_POINTS = [8, 7, 6, 5, 4, 3, 2, 1]


class SyntheticProvider:
    source = DataSource.SYNTHETIC
    version: str | None = None
    telemetry_min_season = SYNTHETIC_SEASON

    def seasons(self, min_season: int, current_year: int) -> list[int]:
        return [SYNTHETIC_SEASON]

    def event_schedule(self, year: int) -> pd.DataFrame:
        if year != SYNTHETIC_SEASON:
            raise SeasonOutOfRange(f"Synthetic mode only provides season {SYNTHETIC_SEASON}.")
        rows = []
        for rnd, name, loc, fmt, sessions, start in EVENTS:
            row: dict[str, object] = {
                "RoundNumber": rnd,
                "Country": "Synthetica",
                "Location": loc,
                "OfficialEventName": f"{name.upper()} (SYNTHETIC)",
                "EventDate": pd.Timestamp(start) + pd.Timedelta(days=2),
                "EventName": name,
                "EventFormat": fmt,
                "F1ApiSupport": True,
            }
            for i, s in enumerate(sessions, start=1):
                day = 0 if i <= 2 else (1 if i <= 4 else 2)
                ts = pd.Timestamp(start) + pd.Timedelta(days=day, hours=4 * ((i - 1) % 2))
                row[f"Session{i}"] = s
                row[f"Session{i}DateUtc"] = ts
            rows.append(row)
        return pd.DataFrame(rows)

    def _session_name(self, round_number: int, session_number: int) -> str:
        for rnd, _, _, _, sessions, _ in EVENTS:
            if rnd == round_number:
                if 1 <= session_number <= len(sessions):
                    return sessions[session_number - 1]
                raise SessionNotFound(f"Round {round_number} has no session {session_number}.")
        raise EventNotFound(f"Synthetic season has no round {round_number}.")

    def session_results(
        self, year: int, round_number: int, session: SessionSummary, *, final: bool = True
    ) -> pd.DataFrame:
        return self.results_by_number(year, round_number, session.number)

    def results_by_number(self, year: int, round_number: int, session_number: int) -> pd.DataFrame:
        if year != SYNTHETIC_SEASON:
            raise SeasonOutOfRange(f"Synthetic mode only provides season {SYNTHETIC_SEASON}.")
        name = self._session_name(round_number, session_number)
        rng = np.random.default_rng(year * 100 + round_number * 10 + session_number)
        order = rng.permutation(len(DRIVERS))
        grid = rng.permutation(len(DRIVERS)) + 1  # a valid starting grid: each slot once
        base_lap = pd.Timedelta(seconds=float(rng.uniform(80.0, 95.0)))

        rows = []
        for pos, idx in enumerate(order, start=1):
            num, abbr, full, team, colour, cc = DRIVERS[idx]
            row: dict[str, object] = {
                "DriverNumber": num,
                "BroadcastName": abbr,
                "Abbreviation": abbr,
                "DriverId": abbr.lower(),
                "TeamName": team,
                "TeamColor": colour,
                "TeamId": team.split()[0].lower(),
                "FirstName": "Synthetic",
                "LastName": f"Driver {abbr[-1]}",
                "FullName": full,
                "HeadshotUrl": "",
                "CountryCode": cc,
                "Position": float(pos),
                "ClassifiedPosition": str(pos),
                "GridPosition": np.nan,
                "Q1": pd.NaT,
                "Q2": pd.NaT,
                "Q3": pd.NaT,
                "Time": pd.NaT,
                "Status": "",
                "Points": np.nan,
                "Laps": np.nan,
            }
            gap = pd.Timedelta(milliseconds=int(150 * (pos - 1) + rng.integers(0, 120)))
            if name in ("Qualifying", "Sprint Qualifying"):
                row["Q1"] = base_lap + gap + pd.Timedelta(milliseconds=600)
                if pos <= 4:
                    row["Q2"] = base_lap + gap + pd.Timedelta(milliseconds=300)
                if pos <= 2:
                    row["Q3"] = base_lap + gap
            elif name.startswith("Practice"):
                row["BestLapTime"] = base_lap + gap + pd.Timedelta(milliseconds=900)
                row["Laps"] = float(rng.integers(18, 32))
            elif name in ("Race", "Sprint"):
                laps = 57 if name == "Race" else 19
                total = base_lap * laps
                row["GridPosition"] = float(grid[pos - 1])
                row["Laps"] = float(laps)
                row["Status"] = "Finished"
                row["Time"] = total if pos == 1 else gap * laps / 4
                table = RACE_POINTS if name == "Race" else SPRINT_POINTS
                row["Points"] = float(table[pos - 1]) if pos <= len(table) else 0.0
            rows.append({**RESULT_COLUMNS, **row})
        frame = pd.DataFrame(rows, columns=list(RESULT_COLUMNS))
        frame.attrs[PROVIDER_ATTR] = "PITWALL synthetic generator"
        return frame

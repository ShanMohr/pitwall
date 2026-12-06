"""Adapters for Jolpica-F1 and OpenF1 responses.

Inputs below are SYNTHETIC samples shaped like each API's documented schema (field names
from the OpenF1 docs and FastF1's Jolpica column mapping). Values are invented; the real
APIs are exercised by tests/integration/test_realdata.py in CI.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from pitwall.config import Settings
from pitwall.data.errors import DataUnavailable
from pitwall.data.frames import PROVIDER_ATTR
from pitwall.data.jolpica import frame_from_jolpica
from pitwall.data.open_provider import apply_team_colours
from pitwall.data.openf1 import frame_from_openf1, match_session_key
from pitwall.data.transform import results_from_frame
from pitwall.main import create_app
from pitwall.models import SessionKind

OPENF1_SESSIONS: list[dict[str, Any]] = [
    {"session_key": 101, "session_name": "Practice 1", "date_start": "2099-03-06T11:30:00+00:00"},
    {"session_key": 102, "session_name": "Practice 2", "date_start": "2099-03-06T15:00:00+00:00"},
    {
        "session_key": 103,
        "session_name": "Practice 3",
        "date_start": "2099-03-07T12:30:00+00:00",
        "is_cancelled": True,
    },
]

OPENF1_DRIVERS: list[dict[str, Any]] = [
    {
        "driver_number": 1,
        "name_acronym": "SYA",
        "full_name": "Synthetic Driver A",
        "first_name": "Synthetic",
        "last_name": "Driver A",
        "broadcast_name": "S DRIVER A",
        "team_name": "Graphite Demo Team",
        "team_colour": "8a93a6",
    },
    {
        "driver_number": 3,
        "name_acronym": "SYC",
        "full_name": "Synthetic Driver C",
        "team_name": "Cobalt Demo Team",
        "team_colour": "3D7BFF",
    },
]


class TestSessionMatching:
    def test_exact_start(self) -> None:
        assert match_session_key(OPENF1_SESSIONS, datetime(2099, 3, 6, 11, 30, tzinfo=UTC)) == 101

    def test_nearest_within_tolerance(self) -> None:
        assert match_session_key(OPENF1_SESSIONS, datetime(2099, 3, 6, 16, 0, tzinfo=UTC)) == 102

    def test_cancelled_sessions_ignored(self) -> None:
        with pytest.raises(DataUnavailable):
            match_session_key(OPENF1_SESSIONS, datetime(2099, 3, 7, 12, 30, tzinfo=UTC))

    def test_no_match_outside_tolerance(self) -> None:
        with pytest.raises(DataUnavailable):
            match_session_key(OPENF1_SESSIONS, datetime(2099, 3, 9, 12, 0, tzinfo=UTC))


class TestOpenF1Results:
    def test_practice(self) -> None:
        results = [
            {"position": 1, "driver_number": 3, "duration": 91.234, "number_of_laps": 24},
            {"position": 2, "driver_number": 1, "duration": 91.5, "number_of_laps": 26},
        ]
        frame = frame_from_openf1(results, OPENF1_DRIVERS, SessionKind.PRACTICE)
        assert frame.attrs[PROVIDER_ATTR] == "OpenF1"
        out = results_from_frame(frame)
        assert [r.abbreviation for r in out] == ["SYC", "SYA"]
        assert out[0].best_lap_ms == 91_234
        assert out[0].team_color == "3D7BFF"
        assert out[1].team_color == "8A93A6"
        assert out[0].laps == 24
        assert out[0].q1_ms is None

    def test_sprint_qualifying_arrays_with_knockouts(self) -> None:
        results = [
            {"position": 1, "driver_number": 1, "duration": [90.1, 89.8, 89.5]},
            {"position": 2, "driver_number": 3, "duration": [90.4, None, None]},
        ]
        out = results_from_frame(
            frame_from_openf1(results, OPENF1_DRIVERS, SessionKind.SPRINT_QUALIFYING)
        )
        assert (out[0].q1_ms, out[0].q2_ms, out[0].q3_ms) == (90_100, 89_800, 89_500)
        assert (out[1].q2_ms, out[1].q3_ms) == (None, None)

    def test_status_flags(self) -> None:
        results = [
            {"position": None, "driver_number": 1, "dnf": True},
            {"position": None, "driver_number": 3, "dsq": True},
        ]
        out = results_from_frame(frame_from_openf1(results, OPENF1_DRIVERS, SessionKind.PRACTICE))
        assert {(r.status, r.classified_position) for r in out} == {
            ("Did not finish", "R"),
            ("Disqualified", "D"),
        }

    def test_unknown_driver_keeps_number(self) -> None:
        results = [{"position": 1, "driver_number": 99, "duration": 90.0}]
        out = results_from_frame(frame_from_openf1(results, [], SessionKind.PRACTICE))
        assert out[0].driver_number == "99"
        assert out[0].team_color is None


def _jolpica_race() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "number": 1,
                "position": 1,
                "positionText": "1",
                "points": 25.0,
                "grid": 2,
                "laps": 57,
                "status": "Finished",
                "driverId": "synthetic_a",
                "driverCode": "SYA",
                "givenName": "Synthetic",
                "familyName": "Driver A",
                "constructorId": "graphite",
                "constructorName": "Graphite Demo Team",
                "totalRaceTime": pd.Timedelta("1:31:44.742"),
            },
            {
                "number": 3,
                "position": 2,
                "positionText": "2",
                "points": 18.0,
                "grid": 1,
                "laps": 57,
                "status": "Finished",
                "driverId": "synthetic_c",
                "driverCode": "SYC",
                "givenName": "Synthetic",
                "familyName": "Driver C",
                "constructorId": "cobalt",
                "constructorName": "Cobalt Demo Team",
                "totalRaceTime": pd.Timedelta(seconds=22.457),
            },
            {
                "number": 4,
                "position": 3,
                "positionText": "R",
                "points": 0.0,
                "grid": 3,
                "laps": 17,
                "status": "Brakes",
                "driverId": "synthetic_d",
                "driverCode": "SYD",
                "givenName": "Synthetic",
                "familyName": "Driver D",
                "constructorId": "cobalt",
                "constructorName": "Cobalt Demo Team",
                "totalRaceTime": pd.NaT,
            },
        ]
    )


class TestJolpica:
    def test_race(self) -> None:
        frame = frame_from_jolpica(_jolpica_race(), SessionKind.RACE)
        assert frame.attrs[PROVIDER_ATTR] == "Jolpica-F1"
        out = results_from_frame(frame)
        assert out[0].full_name == "Synthetic Driver A"
        assert out[0].time_ms == 5_504_742
        assert out[1].time_ms == 22_457  # gap to winner, as published
        assert out[2].time_ms is None
        assert out[2].classified_position == "R"
        assert out[2].status == "Brakes"
        assert out[0].grid_position == 2
        assert out[0].team_color is None  # Jolpica has no colours

    def test_qualifying(self) -> None:
        content = pd.DataFrame(
            [
                {
                    "number": 1,
                    "position": 1,
                    "driverCode": "SYA",
                    "givenName": "Synthetic",
                    "familyName": "Driver A",
                    "constructorName": "Graphite Demo Team",
                    "Q1": pd.Timedelta(seconds=90.5),
                    "Q2": pd.Timedelta(seconds=90.0),
                    "Q3": pd.Timedelta(seconds=89.179),
                }
            ]
        )
        out = results_from_frame(frame_from_jolpica(content, SessionKind.QUALIFYING))
        assert out[0].q3_ms == 89_179
        assert out[0].points is None
        assert out[0].time_ms is None

    def test_team_colours_merged_by_number(self) -> None:
        frame = frame_from_jolpica(_jolpica_race(), SessionKind.RACE)
        coloured = apply_team_colours(frame, OPENF1_DRIVERS)
        out = results_from_frame(coloured)
        assert [r.team_color for r in out] == ["8A93A6", "3D7BFF", None]
        assert coloured.attrs[PROVIDER_ATTR] == "Jolpica-F1"


def test_f1tv_mode_refused_on_public_deployment(tmp_path: Path) -> None:
    settings = Settings(data_mode="f1tv", public_deployment=True, cache_dir=tmp_path)
    with pytest.raises(RuntimeError, match="public deployment"):
        create_app(settings)

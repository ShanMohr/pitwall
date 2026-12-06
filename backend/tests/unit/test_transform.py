from __future__ import annotations

from datetime import UTC, datetime

import numpy as np
import pandas as pd
import pytest
from hypothesis import given
from hypothesis import strategies as st

from pitwall.data.synthetic import SYNTHETIC_NOW, SyntheticProvider
from pitwall.data.transform import (
    events_from_schedule,
    is_missing,
    normalise_hex,
    results_from_frame,
    to_int,
    to_ms,
    to_utc,
)
from pitwall.models import SessionKind


class TestScalars:
    @pytest.mark.parametrize("value", [None, np.nan, pd.NaT, "", "  ", "nan", float("nan")])
    def test_missing_values_are_detected(self, value: object) -> None:
        assert is_missing(value)

    @pytest.mark.parametrize("value", [0, 0.0, "0", "VER", pd.Timedelta(0)])
    def test_zero_like_values_are_not_missing(self, value: object) -> None:
        assert not is_missing(value)

    def test_lap_time_to_ms(self) -> None:
        assert to_ms(pd.Timedelta("0 days 00:01:29.179000")) == 89_179

    def test_ms_rounds_microseconds(self) -> None:
        assert to_ms(pd.Timedelta(microseconds=1_499)) == 1
        assert to_ms(pd.Timedelta(microseconds=1_501)) == 2

    def test_missing_duration_is_none_not_zero(self) -> None:
        assert to_ms(pd.NaT) is None

    @given(st.integers(min_value=0, max_value=10**10))
    def test_ms_roundtrip(self, ms: int) -> None:
        assert to_ms(pd.Timedelta(milliseconds=ms)) == ms

    def test_float_position_to_int(self) -> None:
        assert to_int(3.0) == 3
        assert to_int(np.nan) is None

    def test_naive_utc_becomes_aware(self) -> None:
        result = to_utc(pd.Timestamp("2024-03-01 15:00:00"))
        assert result == datetime(2024, 3, 1, 15, tzinfo=UTC)

    @pytest.mark.parametrize(
        ("raw", "expected"),
        [("3671C6", "3671C6"), ("#e8002d", "E8002D"), ("", None), (np.nan, None), ("xyz", None)],
    )
    def test_team_colour(self, raw: object, expected: str | None) -> None:
        assert normalise_hex(raw) == expected


class TestSchedule:
    def test_events_and_sessions(self) -> None:
        frame = SyntheticProvider().event_schedule(2099)
        events = events_from_schedule(frame, 2099, SYNTHETIC_NOW, telemetry_min_season=2023)
        assert [e.round for e in events] == [1, 2]
        sprint = events[1]
        assert [s.kind for s in sprint.sessions] == [
            SessionKind.PRACTICE,
            SessionKind.SPRINT_QUALIFYING,
            SessionKind.SPRINT,
            SessionKind.QUALIFYING,
            SessionKind.RACE,
        ]
        assert all(s.has_started for s in sprint.sessions)
        assert all(s.start_utc is not None and s.start_utc.tzinfo is UTC for s in sprint.sessions)

    def test_testing_round_zero_is_excluded(self) -> None:
        frame = SyntheticProvider().event_schedule(2099)
        frame.loc[len(frame)] = {**frame.iloc[0].to_dict(), "RoundNumber": 0}
        assert 0 not in [
            e.round
            for e in events_from_schedule(frame, 2099, SYNTHETIC_NOW, telemetry_min_season=2023)
        ]

    def test_future_sessions_not_started(self) -> None:
        frame = SyntheticProvider().event_schedule(2099)
        early = datetime(2099, 3, 6, 12, 0, tzinfo=UTC)  # after FP1 only
        events = events_from_schedule(frame, 2099, early, telemetry_min_season=2023)
        assert [s.has_started for s in events[0].sessions] == [True, False, False, False, False]

    def test_telemetry_flag_follows_provider_coverage(self) -> None:
        frame = SyntheticProvider().event_schedule(2099)
        early = events_from_schedule(frame, 2022, SYNTHETIC_NOW, telemetry_min_season=2023)
        late = events_from_schedule(frame, 2023, SYNTHETIC_NOW, telemetry_min_season=2023)
        assert not early[0].telemetry_available
        assert late[0].telemetry_available

    def test_missing_session_slot_is_skipped(self) -> None:
        frame = SyntheticProvider().event_schedule(2099)
        frame.loc[0, "Session3"] = ""
        sessions = events_from_schedule(frame, 2099, SYNTHETIC_NOW, telemetry_min_season=2023)[
            0
        ].sessions
        assert [s.number for s in sessions] == [1, 2, 4, 5]


class TestResults:
    def test_race_results_sorted_and_typed(self) -> None:
        frame = SyntheticProvider().results_by_number(2099, 1, 5)
        results = results_from_frame(frame)
        assert [r.position for r in results] == [1, 2, 3, 4, 5, 6]
        assert results[0].points == 25.0
        assert results[0].laps == 57
        assert results[0].time_ms is not None
        assert results[0].time_ms > 3_600_000
        assert all(r.q1_ms is None for r in results)

    def test_qualifying_knockout_times(self) -> None:
        results = results_from_frame(SyntheticProvider().results_by_number(2099, 1, 4))
        assert all(r.q1_ms is not None for r in results)
        assert [r.q3_ms is not None for r in results] == [True, True, False, False, False, False]

    def test_practice_best_lap(self) -> None:
        results = results_from_frame(SyntheticProvider().results_by_number(2099, 1, 1))
        assert all(r.best_lap_ms is not None for r in results)
        assert all(r.time_ms is None and r.q1_ms is None for r in results)

    def test_unclassified_drivers_follow_classified(self) -> None:
        frame = SyntheticProvider().results_by_number(2099, 1, 5)
        frame.loc[0, "Position"] = np.nan
        results = results_from_frame(frame)
        assert results[-1].position is None
        assert [r.position for r in results[:-1]] == sorted(r.position or 0 for r in results[:-1])

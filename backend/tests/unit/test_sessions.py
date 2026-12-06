from __future__ import annotations

import pytest

from pitwall.data.sessions import classify_session
from pitwall.models import SessionKind

CONVENTIONAL = ["Practice 1", "Practice 2", "Practice 3", "Qualifying", "Race"]
SPRINT_2021 = ["Practice 1", "Qualifying", "Practice 2", "Sprint Qualifying", "Race"]
SPRINT_2022 = ["Practice 1", "Qualifying", "Practice 2", "Sprint", "Race"]
SPRINT_2023 = ["Practice 1", "Qualifying", "Sprint Shootout", "Sprint", "Race"]
SPRINT_2024 = ["Practice 1", "Sprint Qualifying", "Sprint", "Qualifying", "Race"]


@pytest.mark.parametrize(
    ("event", "expected"),
    [
        (CONVENTIONAL, ["practice", "practice", "practice", "qualifying", "race"]),
        (SPRINT_2021, ["practice", "qualifying", "practice", "sprint", "race"]),
        (SPRINT_2022, ["practice", "qualifying", "practice", "sprint", "race"]),
        (SPRINT_2023, ["practice", "qualifying", "sprint_qualifying", "sprint", "race"]),
        (SPRINT_2024, ["practice", "sprint_qualifying", "sprint", "qualifying", "race"]),
    ],
    ids=["conventional", "2021", "2022", "2023", "2024+"],
)
def test_classification_across_formats(event: list[str], expected: list[str]) -> None:
    assert [classify_session(n, event).value for n in event] == expected


def test_unknown_name() -> None:
    assert classify_session("Shakedown", ["Shakedown"]) is SessionKind.UNKNOWN


def test_case_and_whitespace_insensitive() -> None:
    assert classify_session("  RACE ", ["RACE"]) is SessionKind.RACE

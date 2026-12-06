"""Session naming rules.

FastF1 reports sessions by their published names, and those names changed meaning
across seasons:

* 2021 sprint weekends: the short Saturday race was published as "Sprint Qualifying".
* 2023: the sprint grid was set by a "Sprint Shootout".
* 2024 onward: the sprint grid is set by "Sprint Qualifying" and the race is "Sprint".

So "Sprint Qualifying" is classified from context rather than from the name alone:
it is the sprint race when the event has no session named "Sprint", otherwise it is
the qualifying session for the sprint. Sessions are addressed by their position in the
event (1-5), which is unambiguous in every season.
"""

from __future__ import annotations

from collections.abc import Iterable

from pitwall.models import SessionKind


def classify_session(name: str, event_session_names: Iterable[str]) -> SessionKind:
    n = name.strip().lower()
    names = {s.strip().lower() for s in event_session_names}
    if n.startswith("practice"):
        return SessionKind.PRACTICE
    if n == "qualifying":
        return SessionKind.QUALIFYING
    if n == "sprint shootout":
        return SessionKind.SPRINT_QUALIFYING
    if n == "sprint qualifying":
        return SessionKind.SPRINT_QUALIFYING if "sprint" in names else SessionKind.SPRINT
    if n == "sprint":
        return SessionKind.SPRINT
    if n == "race":
        return SessionKind.RACE
    return SessionKind.UNKNOWN

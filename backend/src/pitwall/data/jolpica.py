"""Official classifications (race, sprint, qualifying) from Jolpica-F1 via FastF1's client.

Jolpica-F1 is the community successor of the Ergast API and needs no account. It does not
publish practice or sprint-qualifying classifications, nor team colours.
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import requests
from fastf1.ergast import Ergast
from fastf1.exceptions import ErgastError
from fastf1.req import RateLimitExceededError

from pitwall.data.errors import DataUnavailable, UpstreamRateLimited, UpstreamUnavailable
from pitwall.data.frames import results_frame
from pitwall.models import SessionKind

PROVIDER = "Jolpica-F1"
SUPPORTED = {SessionKind.RACE, SessionKind.SPRINT, SessionKind.QUALIFYING}


def _get(row: pd.Series, key: str) -> Any:
    value = row.get(key)
    return None if value is None or (not isinstance(value, str) and pd.isna(value)) else value


def frame_from_jolpica(content: pd.DataFrame, kind: SessionKind) -> pd.DataFrame:
    """Map a Jolpica results table (FastF1 column names) onto the results-frame contract."""
    rows: list[dict[str, object]] = []
    for _, r in content.iterrows():
        given, family = _get(r, "givenName") or "", _get(r, "familyName") or ""
        code = _get(r, "driverCode") or family[:3].upper()
        row: dict[str, object] = {
            "DriverNumber": str(_get(r, "number") or _get(r, "driverNumber") or ""),
            "BroadcastName": f"{given[:1]} {family.upper()}".strip(),
            "Abbreviation": code,
            "DriverId": _get(r, "driverId") or "",
            "TeamName": _get(r, "constructorName") or "",
            "TeamId": _get(r, "constructorId") or "",
            "FirstName": given,
            "LastName": family,
            "FullName": f"{given} {family}".strip(),
            "Position": _get(r, "position"),
            "ClassifiedPosition": _get(r, "positionText") or "",
        }
        if kind is SessionKind.QUALIFYING:
            row.update(Q1=_get(r, "Q1"), Q2=_get(r, "Q2"), Q3=_get(r, "Q3"))
        else:
            row.update(
                GridPosition=_get(r, "grid"),
                Status=_get(r, "status") or "",
                Points=_get(r, "points"),
                Laps=_get(r, "laps"),
                # Winner: total time. Others: gap to winner (as published), else NaT.
                Time=_get(r, "totalRaceTime"),
            )
        rows.append(row)
    return results_frame(rows, PROVIDER)


def fetch_jolpica_results(year: int, round_number: int, kind: SessionKind) -> pd.DataFrame:
    if kind not in SUPPORTED:
        raise DataUnavailable(f"Jolpica-F1 does not publish {kind.value} classifications.")
    ergast = Ergast(result_type="pandas", auto_cast=True)
    method = {
        SessionKind.RACE: ergast.get_race_results,
        SessionKind.SPRINT: ergast.get_sprint_results,
        SessionKind.QUALIFYING: ergast.get_qualifying_results,
    }[kind]
    try:
        response = method(season=year, round=round_number)
    except RateLimitExceededError as exc:
        raise UpstreamRateLimited("Jolpica-F1 rate limit reached; try again shortly.") from exc
    except (requests.RequestException, ErgastError) as exc:
        raise UpstreamUnavailable("Could not reach Jolpica-F1.") from exc
    content = getattr(response, "content", None)
    if not content or content[0].empty:
        raise DataUnavailable("This classification has not been published.")
    return frame_from_jolpica(content[0], kind)

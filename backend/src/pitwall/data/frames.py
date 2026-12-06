"""The internal results-frame contract.

Every provider returns session results as a DataFrame with FastF1's ``SessionResults``
columns, plus one PITWALL extension column, ``BestLapTime`` (practice best lap), which
FastF1 does not provide. Missing values are NaN/NaT — never zero.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

RESULT_COLUMNS: dict[str, Any] = {
    "DriverNumber": "",
    "BroadcastName": "",
    "Abbreviation": "",
    "DriverId": "",
    "TeamName": "",
    "TeamColor": "",
    "TeamId": "",
    "FirstName": "",
    "LastName": "",
    "FullName": "",
    "HeadshotUrl": "",
    "CountryCode": "",
    "Position": np.nan,
    "ClassifiedPosition": "",
    "GridPosition": np.nan,
    "Q1": pd.NaT,
    "Q2": pd.NaT,
    "Q3": pd.NaT,
    "Time": pd.NaT,
    "Status": "",
    "Points": np.nan,
    "Laps": np.nan,
    "BestLapTime": pd.NaT,
}

PROVIDER_ATTR = "pitwall_provider"


def results_frame(rows: list[dict[str, object]], provider: str) -> pd.DataFrame:
    """Build a results frame, filling absent columns with their missing-value marker."""
    filled = [{**RESULT_COLUMNS, **row} for row in rows]
    frame = pd.DataFrame(filled, columns=list(RESULT_COLUMNS))
    frame.attrs[PROVIDER_ATTR] = provider
    return frame


def seconds_to_timedelta(value: object) -> pd.Timedelta | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int | float) and not np.isnan(value):
        return pd.Timedelta(seconds=float(value))
    return None

"""The boundary between PITWALL and its data sources.

Providers return DataFrames in FastF1's column schema (see :mod:`pitwall.data.frames`),
so the conversion and analysis code above this boundary is source-agnostic and runs
offline in tests against :mod:`pitwall.data.synthetic`.

Implementations:

* :class:`~pitwall.data.open_provider.OpenDataProvider` — free sources, no account
  (FastF1 schedule, Jolpica-F1, OpenF1). Used for the public deployment.
* :class:`~pitwall.data.f1tv_provider.F1TVProvider` — FastF1 live-timing archive with the
  user's *own* F1TV account. Local use only; refused when ``public_deployment`` is set.
* :class:`~pitwall.data.synthetic.SyntheticProvider` — labelled synthetic data.
"""

from __future__ import annotations

from typing import Protocol

import pandas as pd

from pitwall.models import DataSource, SessionSummary


class DataProvider(Protocol):
    source: DataSource
    version: str | None
    telemetry_min_season: int

    def seasons(self, min_season: int, current_year: int) -> list[int]:
        """Seasons this provider can serve, oldest first."""
        ...

    def event_schedule(self, year: int) -> pd.DataFrame:
        """Event schedule in FastF1 ``EventSchedule`` column schema."""
        ...

    def session_results(
        self, year: int, round_number: int, session: SessionSummary, *, final: bool
    ) -> pd.DataFrame:
        """Classification in the results-frame contract. ``final``: results won't change."""
        ...

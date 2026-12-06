"""LOCAL-ONLY: FastF1's live-timing archive, signed in with the user's own F1TV account.

Since FastF1 v3.9.0 (October 2026) most of the F1 timing data needs an F1TV Access, Pro or
Premium subscription. This provider lets someone with their own subscription run PITWALL
on their machine with 2018+ data. Credentials are read by FastF1 from ``F1_USERNAME`` /
``F1_PASSWORD`` and are never handled by PITWALL. It must never back a public server —
that would share one person's account with every visitor — so the app refuses to start
in this mode when ``PITWALL_PUBLIC_DEPLOYMENT=true``.
"""

from __future__ import annotations

from pathlib import Path

import fastf1
import pandas as pd
import requests
from fastf1.exceptions import F1AuthError
from fastf1.req import RateLimitExceededError

from pitwall.data.errors import (
    DataUnavailable,
    EventNotFound,
    UpstreamRateLimited,
    UpstreamUnavailable,
)
from pitwall.data.fastf1_setup import configure_fastf1_cache, fastf1_version
from pitwall.data.frames import PROVIDER_ATTR, RESULT_COLUMNS
from pitwall.data.schedule import fetch_schedule
from pitwall.models import DataSource, SessionSummary

PROVIDER = "F1 live timing via FastF1 (F1TV account)"


class F1TVProvider:
    source = DataSource.F1TV
    telemetry_min_season = 2018

    def __init__(self, cache_dir: Path) -> None:
        configure_fastf1_cache(cache_dir)
        self.version: str | None = fastf1_version()

    def seasons(self, min_season: int, current_year: int) -> list[int]:
        return list(range(min_season, current_year + 1))

    def event_schedule(self, year: int) -> pd.DataFrame:
        return fetch_schedule(year)

    def session_results(
        self, year: int, round_number: int, session: SessionSummary, *, final: bool
    ) -> pd.DataFrame:
        try:
            ff1_session = fastf1.get_session(year, round_number, session.number)
            # Results only: skip laps/telemetry/weather/messages to keep memory low.
            ff1_session.load(laps=False, telemetry=False, weather=False, messages=False)
            results = pd.DataFrame(ff1_session.results)
        except F1AuthError as exc:
            raise UpstreamUnavailable(
                "F1TV sign-in failed. Set F1_USERNAME and F1_PASSWORD for your own account."
            ) from exc
        except RateLimitExceededError as exc:
            raise UpstreamRateLimited("Upstream rate limit reached; try again shortly.") from exc
        except requests.RequestException as exc:
            raise UpstreamUnavailable("Could not reach the timing data service.") from exc
        except ValueError as exc:
            raise EventNotFound(str(exc)) from exc
        if results.empty:
            raise DataUnavailable(
                "Results could not be loaded: not published, or the service is unreachable."
            )
        missing_cols = {c: m for c, m in RESULT_COLUMNS.items() if c not in results}
        results = results.assign(**missing_cols)
        results.attrs[PROVIDER_ATTR] = PROVIDER
        return results

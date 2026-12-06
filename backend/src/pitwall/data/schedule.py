"""Event schedules via FastF1. FastF1's schedule backend does not require an account."""

from __future__ import annotations

import fastf1
import pandas as pd
import requests
from fastf1.req import RateLimitExceededError

from pitwall.data.errors import EventNotFound, UpstreamRateLimited, UpstreamUnavailable


def fetch_schedule(year: int) -> pd.DataFrame:
    try:
        schedule = fastf1.get_event_schedule(year, include_testing=False)
    except RateLimitExceededError as exc:
        raise UpstreamRateLimited("Upstream rate limit reached; try again shortly.") from exc
    except requests.RequestException as exc:
        raise UpstreamUnavailable(f"Could not fetch the {year} schedule.") from exc
    except ValueError as exc:
        raise EventNotFound(f"No schedule is available for {year}.") from exc
    frame = pd.DataFrame(schedule)
    if frame.empty:
        raise UpstreamUnavailable(f"The {year} schedule could not be retrieved.")
    return frame

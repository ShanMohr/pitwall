"""Public API schemas.

Units are fixed and stated in field names: durations are integer milliseconds (``*_ms``),
timestamps are ISO-8601 UTC. Missing data is ``null`` — never zero-filled.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class DataSource(StrEnum):
    OPEN = "open"  # FastF1 schedule + Jolpica-F1 + OpenF1, no account needed
    F1TV = "f1tv"  # FastF1 live-timing archive with the user's own F1TV account (local only)
    SYNTHETIC = "synthetic"  # labelled synthetic data for tests and demo mode


class SessionKind(StrEnum):
    PRACTICE = "practice"
    QUALIFYING = "qualifying"
    SPRINT_QUALIFYING = "sprint_qualifying"
    SPRINT = "sprint"
    RACE = "race"
    UNKNOWN = "unknown"


class Meta(BaseModel):
    """Provenance attached to every response so the UI can label data honestly."""

    source: DataSource
    synthetic: bool = Field(description="True when the payload is synthetic and not real F1 data.")
    generated_at: datetime
    fastf1_version: str | None = None
    attribution: str


class Envelope[T](BaseModel):
    data: T
    meta: Meta


class _Model(BaseModel):
    model_config = ConfigDict(frozen=True)


class Season(_Model):
    year: int
    telemetry_available: bool = Field(
        description="Car telemetry and position data can be served for this season."
    )


class SessionSummary(_Model):
    number: int = Field(ge=1, le=5, description="Position of the session within the event (1-5).")
    name: str = Field(description="Session name exactly as published in the schedule.")
    kind: SessionKind
    start_utc: datetime | None
    has_started: bool


class EventSummary(_Model):
    round: int
    name: str
    official_name: str
    country: str
    location: str
    event_format: str
    date_utc: datetime | None
    telemetry_available: bool
    sessions: list[SessionSummary]


class DriverResult(_Model):
    driver_number: str
    abbreviation: str
    full_name: str
    team_name: str
    team_color: str | None = Field(
        description="Hex colour without '#', as published; null if absent."
    )
    country_code: str | None
    position: int | None
    classified_position: str | None
    grid_position: int | None
    status: str | None
    points: float | None
    laps: int | None
    q1_ms: int | None
    q2_ms: int | None
    q3_ms: int | None
    time_ms: int | None = Field(
        description="Race/sprint: winner's total time, gap to winner for others. Null otherwise."
    )
    best_lap_ms: int | None = Field(description="Practice: best lap time. Null otherwise.")


class SessionResults(_Model):
    year: int
    round: int
    event_name: str
    session: SessionSummary
    data_provider: str = Field(description="Upstream source(s) of this classification.")
    results: list[DriverResult]


class Health(_Model):
    status: str
    version: str
    data_mode: DataSource
    fastf1_version: str | None


class ErrorBody(_Model):
    code: str
    message: str


class ErrorResponse(_Model):
    error: ErrorBody

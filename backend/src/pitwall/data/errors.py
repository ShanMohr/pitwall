"""Domain errors. Each carries a stable machine-readable code and an HTTP status."""

from __future__ import annotations


class PitwallError(Exception):
    code = "INTERNAL_ERROR"
    status_code = 500

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFound(PitwallError):
    code = "NOT_FOUND"
    status_code = 404


class SeasonOutOfRange(NotFound):
    code = "SEASON_OUT_OF_RANGE"


class EventNotFound(NotFound):
    code = "EVENT_NOT_FOUND"


class SessionNotFound(NotFound):
    code = "SESSION_NOT_FOUND"


class SessionNotStarted(PitwallError):
    code = "SESSION_NOT_STARTED"
    status_code = 409


class DataUnavailable(NotFound):
    """The session exists but the requested data was not published or could not be loaded."""

    code = "DATA_UNAVAILABLE"


class UpstreamRateLimited(PitwallError):
    code = "UPSTREAM_RATE_LIMITED"
    status_code = 503


class UpstreamUnavailable(PitwallError):
    code = "UPSTREAM_UNAVAILABLE"
    status_code = 502

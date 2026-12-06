"""HTTP routes (``/api/v1``). Handlers are sync ``def`` so FastAPI runs blocking FastF1
loads in its threadpool instead of stalling the event loop."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Request

from pitwall import __version__
from pitwall.models import (
    Envelope,
    ErrorResponse,
    EventSummary,
    Health,
    Season,
    SessionResults,
)
from pitwall.service import PitwallService

router = APIRouter(prefix="/api/v1")

_errors: dict[int | str, dict[str, object]] = {
    404: {"model": ErrorResponse, "description": "Season, event, session or data not found"},
    409: {"model": ErrorResponse, "description": "Session has not taken place yet"},
    502: {"model": ErrorResponse, "description": "Upstream data service unavailable"},
    503: {"model": ErrorResponse, "description": "Upstream rate limit reached"},
}


def get_service(request: Request) -> PitwallService:
    service: PitwallService = request.app.state.service
    return service


Service = Annotated[PitwallService, Depends(get_service)]
Year = Annotated[int, Path(ge=1950, le=2100, description="Championship season")]
Round = Annotated[int, Path(ge=1, le=30, description="Round number within the season")]
SessionNo = Annotated[int, Path(ge=1, le=5, description="Session position within the event")]


@router.get("/health", tags=["meta"])
def health(service: Service) -> Health:
    return Health(
        status="ok",
        version=__version__,
        data_mode=service.provider.source,
        fastf1_version=service.provider.version,
    )


@router.get("/seasons", tags=["sessions"])
def list_seasons(service: Service) -> Envelope[list[Season]]:
    return Envelope(data=service.seasons(), meta=service.meta())


@router.get("/seasons/{year}/events", tags=["sessions"], responses=_errors)
def list_events(year: Year, service: Service) -> Envelope[list[EventSummary]]:
    return Envelope(data=service.events(year), meta=service.meta())


@router.get("/seasons/{year}/events/{round}", tags=["sessions"], responses=_errors)
def get_event(year: Year, round: Round, service: Service) -> Envelope[EventSummary]:
    return Envelope(data=service.event(year, round), meta=service.meta())


@router.get(
    "/seasons/{year}/events/{round}/sessions/{session}/results",
    tags=["sessions"],
    responses=_errors,
)
def get_session_results(
    year: Year, round: Round, session: SessionNo, service: Service
) -> Envelope[SessionResults]:
    return Envelope(data=service.session_results(year, round, session), meta=service.meta())

"""ASGI application factory.

Run locally with ``uv run uvicorn pitwall.main:create_app --factory --reload``. A factory
(rather than a module-level ``app``) means importing this module never initialises FastF1.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import UTC, datetime

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from pitwall import __version__
from pitwall.api.routes import router
from pitwall.cache import ResponseCache
from pitwall.config import Settings, get_settings
from pitwall.data.errors import PitwallError, UpstreamRateLimited
from pitwall.data.provider import DataProvider
from pitwall.service import PitwallService

log = logging.getLogger("pitwall")

DESCRIPTION = """
Historical Formula 1 session data for the PITWALL telemetry lab.

* Durations are integer **milliseconds**; timestamps are **UTC**.
* Every response carries `meta.source` and `meta.synthetic` so clients can label data honestly.
* Not a live-timing service.

PITWALL is an independent, unofficial project and is not affiliated with Formula 1,
the FIA or any racing team.
"""


def _build_provider(
    settings: Settings, cache: ResponseCache
) -> tuple[DataProvider, Callable[[], datetime] | None]:
    """Imports are local so that synthetic mode and tests never import FastF1."""
    if settings.data_mode == "synthetic":
        from pitwall.data.synthetic import SYNTHETIC_NOW, SyntheticProvider

        return SyntheticProvider(), lambda: SYNTHETIC_NOW
    if settings.data_mode == "f1tv":
        if settings.public_deployment:
            raise RuntimeError(
                "f1tv mode uses a personal F1TV account and must not run on a public "
                "deployment. Use PITWALL_DATA_MODE=open."
            )
        from pitwall.data.f1tv_provider import F1TVProvider

        return F1TVProvider(settings.cache_dir), None
    from pitwall.data.open_provider import OpenDataProvider

    return OpenDataProvider(settings.cache_dir, cache), None


def create_app(
    settings: Settings | None = None,
    *,
    provider: DataProvider | None = None,
    clock: Callable[[], datetime] | None = None,
) -> FastAPI:
    settings = settings or get_settings()
    logging.basicConfig(level=settings.log_level)

    # The cache's clock is late-bound so the provider choice can set it (synthetic calendar).
    current: list[Callable[[], datetime]] = [clock or (lambda: datetime.now(UTC))]
    cache = ResponseCache(settings.cache_dir / "responses", clock=lambda: current[0]())
    if provider is None:
        provider, provider_clock = _build_provider(settings, cache)
        if clock is None and provider_clock is not None:
            current[0] = provider_clock
    clock = current[0]

    service = PitwallService(provider, cache, min_season=settings.min_season, clock=clock)

    app = FastAPI(
        title="PITWALL API",
        version=__version__,
        description=DESCRIPTION,
        license_info={"name": "MIT", "identifier": "MIT"},
    )
    app.state.service = service
    app.add_middleware(GZipMiddleware, minimum_size=1024)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["GET"],
        allow_headers=["*"],
    )

    @app.exception_handler(PitwallError)
    async def _pitwall_error(_: Request, exc: PitwallError) -> JSONResponse:
        headers = {"Retry-After": "30"} if isinstance(exc, UpstreamRateLimited) else None
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "message": exc.message}},
            headers=headers,
        )

    @app.exception_handler(Exception)
    async def _unexpected(_: Request, exc: Exception) -> JSONResponse:
        log.exception("Unhandled error", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"error": {"code": "INTERNAL_ERROR", "message": "Unexpected server error."}},
        )

    app.include_router(router)
    return app

"""Runtime configuration, read from environment variables (prefix ``PITWALL_``)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="PITWALL_", env_file=".env", extra="ignore")

    # "open":      genuine data from free sources, no account (FastF1 schedule, Jolpica-F1,
    #              OpenF1). The only mode allowed on a public deployment.
    # "f1tv":      FastF1 live-timing archive with YOUR OWN F1TV account (local use only;
    #              FastF1 reads F1_USERNAME / F1_PASSWORD).
    # "synthetic": the labelled synthetic dataset, for tests and offline development.
    data_mode: Literal["open", "f1tv", "synthetic"] = "open"

    # Set on any internet-facing host. Refuses "f1tv" mode so one person's subscription is
    # never shared with the public.
    public_deployment: bool = False

    cache_dir: Path = Path(".cache/pitwall")

    # Oldest season offered. Classifications exist back to 1950 in Jolpica-F1; PITWALL's
    # analysis is designed around the modern data era, so it starts at 2018 by default.
    min_season: int = Field(default=2018, ge=1950)

    # Comma-separated list of browser origins allowed to call the API.
    cors_origins: str = "http://localhost:5173"

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

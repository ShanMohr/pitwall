from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from pitwall.config import Settings
from pitwall.data.synthetic import SYNTHETIC_NOW, SyntheticProvider
from pitwall.main import create_app


class CountingProvider(SyntheticProvider):
    """Synthetic provider that records upstream calls, to prove caching works."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, tuple[int, ...]]] = []

    def event_schedule(self, year: int) -> pd.DataFrame:
        self.calls.append(("schedule", (year,)))
        return super().event_schedule(year)

    def results_by_number(self, year: int, round_number: int, session_number: int) -> pd.DataFrame:
        self.calls.append(("results", (year, round_number, session_number)))
        return super().results_by_number(year, round_number, session_number)


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(data_mode="synthetic", cache_dir=tmp_path / "cache")


@pytest.fixture
def provider() -> CountingProvider:
    return CountingProvider()


@pytest.fixture
def client(settings: Settings, provider: CountingProvider) -> Iterator[TestClient]:
    app = create_app(settings, provider=provider, clock=lambda: SYNTHETIC_NOW)
    with TestClient(app) as c:
        yield c

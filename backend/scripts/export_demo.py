"""Export the SYNTHETIC demo dataset used by the static frontend when no backend is reachable.

Every file is a verbatim API response from synthetic mode, so ``meta.synthetic`` is true
and the frontend labels it. Usage:

    uv run python scripts/export_demo.py ../frontend/public/demo
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

from pitwall.config import Settings
from pitwall.data.synthetic import SYNTHETIC_NOW, SyntheticProvider
from pitwall.main import create_app


def export(out_dir: Path) -> list[str]:
    written: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        app = create_app(
            Settings(data_mode="synthetic", cache_dir=Path(tmp)),
            provider=SyntheticProvider(),
            clock=lambda: SYNTHETIC_NOW,
        )
        with TestClient(app) as client:
            urls = ["/api/v1/seasons"]
            for season in client.get("/api/v1/seasons").json()["data"]:
                year = season["year"]
                events_url = f"/api/v1/seasons/{year}/events"
                urls.append(events_url)
                for event in client.get(events_url).json()["data"]:
                    base = f"{events_url}/{event['round']}"
                    urls.append(base)
                    urls += [f"{base}/sessions/{s['number']}/results" for s in event["sessions"]]
            for url in urls:
                response = client.get(url)
                response.raise_for_status()
                body = response.json()
                assert body["meta"]["synthetic"] is True, url
                target = out_dir / f"{url.lstrip('/')}.json"
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(body, indent=1, sort_keys=True) + "\n")
                written.append(url)
    return written


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "demo")
    for url in export(out):
        print(url)

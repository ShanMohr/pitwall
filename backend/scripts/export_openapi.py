"""Write the OpenAPI schema to a file (used for docs and frontend type generation).

Usage: uv run python scripts/export_openapi.py ../docs/openapi.json
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from pitwall.config import Settings
from pitwall.main import create_app


def main(out: str) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        app = create_app(Settings(data_mode="synthetic", cache_dir=Path(tmp)))
        schema = app.openapi()
    Path(out).write_text(json.dumps(schema, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "openapi.json")

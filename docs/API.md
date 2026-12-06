# API reference

The authoritative reference is the OpenAPI schema. A running server serves it interactively
at **`/docs`** (Swagger UI) and **`/redoc`**, and the committed copy is
[`docs/openapi.json`](openapi.json). CI fails if the code and the committed schema drift.

Base path: `/api/v1`. All endpoints are `GET` and read-only.

## Response envelope

```json
{
  "data": { "...": "..." },
  "meta": {
    "source": "open",
    "synthetic": false,
    "generated_at": "2026-12-06T14:00:00Z",
    "fastf1_version": "3.10.0",
    "attribution": "Data via FastF1 (schedule), Jolpica-F1 and OpenF1. PITWALL is unofficial …"
  }
}
```

`meta.synthetic` is `true` only for synthetic data. Clients must label such data visibly.

## Endpoints (v0.1)

| Endpoint | Returns |
|---|---|
| `GET /health` | Status, version, data mode |
| `GET /seasons` | Supported seasons (newest first) with `telemetry_available` |
| `GET /seasons/{year}/events` | Events with their sessions (`number`, `name`, `kind`, `start_utc`, `has_started`) |
| `GET /seasons/{year}/events/{round}` | One event |
| `GET /seasons/{year}/events/{round}/sessions/{n}/results` | Classification, plus `data_provider` naming the upstream source |

## Examples

```bash
curl http://localhost:8000/api/v1/seasons/2024/events/1
curl http://localhost:8000/api/v1/seasons/2024/events/1/sessions/4/results   # qualifying
```

Errors follow the model in [ARCHITECTURE.md](ARCHITECTURE.md#error-model).

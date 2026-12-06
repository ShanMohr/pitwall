# Architecture

PITWALL is a Python API plus a React single-page app. The API owns everything related to
data (fetching, caching, cleaning, resampling and calculation), so the browser only renders
results and every number can be traced to tested Python code.

```
┌───────────────────────────── Browser ─────────────────────────────┐
│ React + TypeScript (Vite)                                          │
│ ECharts (synchronised charts) · SVG circuit map · Canvas replay    │
│ Data-source badge: REAL (sources) / SYNTHETIC DEMO                 │
└──────────────┬───────────────────────────────▲─────────────────────┘
               │ GET /api/v1/…  (JSON, gzip)   │ meta.source, meta.synthetic
┌──────────────▼───────────────────────────────┴─────────────────────┐
│ FastAPI app (pitwall.main.create_app)                               │
│   api/routes.py      HTTP layer: validation, envelopes, OpenAPI     │
│   service.py         season checks, cache policy, provenance        │
│   cache/store.py     memory LRU → JSON on disk, TTL, per-key locks  │
│   data/transform.py  pure DataFrame → model conversions (tested)    │
│   data/provider.py   ── DataProvider protocol ──────────────────┐   │
│        open_provider.py   FastF1 schedule · Jolpica-F1 · OpenF1  │   │
│        f1tv_provider.py   FastF1 + your own F1TV (local only)    │   │
│        synthetic.py       labelled synthetic data (tests, demo)  │   │
└──────────────────────────────────────────────────────────────────┴───┘
```

## Frontend data flow

- `state/connection.ts` holds the data-source mode (`probing → live`, or `waking → demo`),
  and `useConnectionMonitor` keeps it current. Real data always wins: in demo mode the API
  is polled every 30 s, and the app switches back when it answers.
- Every query key includes the mode, so real and synthetic responses never share a cache
  entry, and switching modes clears the cache.
- Labelling uses both the connection mode and each response's `meta.synthetic`, so even a
  server misconfigured into synthetic mode is shown as synthetic.
- The synthetic demo files are verbatim responses from the backend's synthetic mode
  (`backend/scripts/export_demo.py`). CI fails if they drift.

## Key design decisions

Each significant decision has an Architecture Decision Record (ADR) in [`docs/adr`](adr):

| ADR | Decision |
|---|---|
| [0001](adr/0001-data-sources.md) | Hybrid free data sources; F1TV mode is local-only |
| [0002](adr/0002-charting-and-rendering.md) | ECharts for charts, SVG for the circuit map, Canvas for replay |
| [0003](adr/0003-session-addressing.md) | Address sessions by position, classify sprint formats from context |

## The provider boundary

Providers return **pandas DataFrames in FastF1's column schema**. The contract lives in
[`data/frames.py`](../backend/src/pitwall/data/frames.py). This has three consequences:

1. Swapping or adding a data source touches one module. That was put to the test when
   F1's October 2026 authentication change arrived mid-build.
2. The same conversion code runs for real and synthetic data, so the offline test-suite
   exercises the production code path.
3. Each frame records which upstream produced it (`frame.attrs["pitwall_provider"]`), and
   the API returns it as `data_provider`. Users see exactly where a classification came from.

## Caching

| Layer | What | Where | Lifetime |
|---|---|---|---|
| FastF1 HTTP cache | raw schedule / Jolpica responses | `$PITWALL_CACHE_DIR/fastf1` | managed by FastF1 |
| OpenF1 cache | raw OpenF1 JSON | response cache | final sessions: forever. Recent: 30 min |
| Response cache | processed API payloads | memory (128 items) + JSON files | see TTL policy |

The TTL policy is implemented and unit-tested in `cache/store.py`:

- Schedules for past seasons never expire. The current season refreshes every 6 hours.
- Results refresh every 10 minutes for the first 6 hours, then hourly, and become final
  after 7 days. Stewards' penalties can still change results in the days after a race.
- `has_started` is recomputed on every read, so a cached schedule never shows a stale state.

Concurrent requests for the same uncached key wait on a per-key lock, so the upstream is
called once. That matters on the 512 MB free tier, where duplicate loads would multiply
memory use.

## Error model

All errors return `{"error": {"code": "...", "message": "..."}}` with a stable `code`:

| HTTP | code | Meaning |
|---|---|---|
| 404 | `SEASON_OUT_OF_RANGE`, `EVENT_NOT_FOUND`, `SESSION_NOT_FOUND` | Bad identifiers |
| 404 | `DATA_UNAVAILABLE` | Session exists but data was not published or isn't in the free sources |
| 409 | `SESSION_NOT_STARTED` | Session is in the future. No upstream request is made |
| 502 | `UPSTREAM_UNAVAILABLE` | A data source could not be reached |
| 503 | `UPSTREAM_RATE_LIMITED` | Upstream rate limit. Includes `Retry-After` |

## Concurrency model

Route handlers are plain `def`. FastAPI runs them in a threadpool, so blocking FastF1 and
HTTP calls don't stall the event loop. FastF1's cache is process-global and configured once.

## Testing strategy

- **Unit tests (offline):** every conversion rule, session classification across all
  sprint formats, cache expiry and persistence, HTTP error mapping with in-process fakes,
  provider routing, and API behaviour, including "repeat requests don't hit upstream".
- **Real-data integration (manual CI workflow):** assertions against publicly known
  results. See [VERIFICATION.md](VERIFICATION.md).
- `mypy --strict`, Ruff, and an OpenAPI drift check run on every pull request.

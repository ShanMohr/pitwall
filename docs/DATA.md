# Data sources, coverage and limitations

PITWALL shows genuine Formula 1 data from free, community-run sources. It never invents
values. Missing data is shown as missing, and synthetic data is always labelled.

## Sources

| Source | What PITWALL uses | Account? | Licence / terms |
|---|---|---|---|
| [FastF1](https://github.com/theOehrly/Fast-F1) | Event schedules. Client for Jolpica-F1 | No (for these features) | MIT |
| [Jolpica-F1](https://github.com/jolpica/jolpica-f1) | Race, sprint and qualifying classifications | No | [Terms of Use](https://github.com/jolpica/jolpica-f1/blob/main/TERMS.md), rate-limited |
| [OpenF1](https://openf1.org) | Practice and sprint-qualifying results, team colours. Telemetry and positions from v0.2 | No (historical) | Free for historical data |

All three are unofficial and not associated with Formula 1. Underlying F1 data is
© Formula One World Championship Ltd. PITWALL does **not** redistribute raw data. It
fetches data at runtime, caches it locally (git-ignored), and serves derived views with
attribution.

## The October 2026 change, and why PITWALL uses a hybrid

FastF1 historically read F1's live-timing archive without an account. In October 2026,
Formula 1 added an authentication requirement to its data APIs. FastF1 v3.9.0 responded
by supporting sign-in with an F1TV Access (or higher) subscription, which is now needed
for most of that data.

PITWALL therefore runs in one of three modes (`PITWALL_DATA_MODE`):

| Mode | Sources | Telemetry coverage | Where it may run |
|---|---|---|---|
| `open` (default) | FastF1 schedule, Jolpica-F1, OpenF1 | **2023 onward** | Anywhere, including the public demo |
| `f1tv` | FastF1 with **your own** F1TV account | 2018 onward | **Your machine only** |
| `synthetic` | Built-in synthetic generator | Synthetic season 2099 | Tests, offline development, demo fallback |

`f1tv` mode is refused when `PITWALL_PUBLIC_DEPLOYMENT=true`. A public server signed in
with one person's subscription would share that account with every visitor.

## Coverage in `open` mode

| Data | Coverage | Source |
|---|---|---|
| Calendar and session times | 2018 onward (configurable) | FastF1 |
| Race and sprint classifications (incl. points, status, grid) | 2018 onward | Jolpica-F1 |
| Qualifying (Q1/Q2/Q3) | 2018 onward | Jolpica-F1 |
| Practice classification (best lap, laps) | 2023 onward | OpenF1 |
| Sprint qualifying / shootout | 2023 onward | OpenF1 |
| Team colours | 2023 onward (null before) | OpenF1 |
| Car telemetry, positions, stints, pit stops, weather, race control | 2023 onward (v0.2+) | OpenF1 |

Requests for data outside these ranges return `DATA_UNAVAILABLE` with an explanation.
PITWALL never substitutes approximate values.

## Units and conventions

- Durations are integer **milliseconds** (`*_ms`), rounded half-to-even from the source
  precision. Timestamps are ISO-8601 **UTC**.
- `time_ms` in race and sprint results follows the official classification: the
  winner's total race time, then each finisher's **gap to the winner** as published.
  It is null for lapped or retired drivers.
- Team colours are 6-digit hex without `#`, exactly as published.
- `null` means "not published or not available". It never means zero.

## Telemetry limitations (apply from v0.2)

- **Sample rate:** about 3.7 Hz for car data and positions in OpenF1. At 300 km/h a car
  covers about 22 m between samples, so exact braking points cannot be resolved.
  Corner-analysis outputs will carry this uncertainty.
- **Brake** is on/off (0 or 100), **not brake pressure**. PITWALL labels it "Brake (on/off)".
- **Throttle** is pedal position in percent, not engine torque.
- **Position data** (X/Y/Z) is approximate and not precise enough to determine exact
  racing lines. The circuit map says so.
- **DRS** is published as status codes. The mapping PITWALL uses will be documented with
  the telemetry endpoint.
- Distance-based comparison requires resampling onto a common distance grid. The method
  (integration of speed over time, then linear interpolation) and its error characteristics
  will be documented here when the telemetry endpoint lands.

## Session naming across seasons

See [ADR 0003](adr/0003-session-addressing.md). In short, "Sprint Qualifying" meant the
sprint race itself in 2021, and the sprint-grid session from 2024 onward. PITWALL
classifies it from the event's other session names.

## Synthetic data

Synthetic data lives in `backend/src/pitwall/data/synthetic.py`. It uses an invented season
(2099), invented events at "Demo Circuit" venues, and drivers named "Synthetic Driver A–F".
Every synthetic API response has `meta.synthetic: true` and an attribution starting with
"SYNTHETIC DATA". Test fixtures shaped like Jolpica-F1 and OpenF1 responses contain invented
values and say so in their docstrings.

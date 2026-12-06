# Real-data verification log

PITWALL's development environment cannot reach the F1 data sources, and the automated
test-suite runs offline against **synthetic** fixtures. Real-data behaviour is verified
separately by the manually triggered
[Real-data integration workflow](../.github/workflows/realdata.yml), whose assertions use
publicly known results (e.g. the 2024 Bahrain GP pole sitter).

**A feature is only marked as verified here after that workflow has actually passed.**
Each entry links to the workflow run so anyone can inspect the evidence.

| Date (UTC) | Version / commit | Checks | Result | Run |
|---|---|---|---|---|
| 2026-12-06 | `ab7fbd9` (main, after #23) | 7/7: meta is real; 2024 calendar (24 rounds, Bahrain first); 2021 British GP sprint classified as `sprint`; 2024 Bahrain qualifying (20 drivers, VER pole, Q3 time and team colour present, Jolpica-F1 + OpenF1); 2024 Bahrain race (VER 1st, PER 2nd, 57 laps, ≥ 25 pts); 2024 Bahrain FP1 from OpenF1 (≥ 20 drivers, best laps, team colours); 2022 practice correctly reported `DATA_UNAVAILABLE` | ✅ Passed | [run 47675373891](https://github.com/ShanMohr/pitwall/actions/runs/47675373891) |

## What this verifies

- Retrieval and transformation of **schedules** (FastF1), **race and qualifying
  classifications** (Jolpica-F1) and **practice classifications and team colours**
  (OpenF1) against real data.
- Session classification for the 2021 sprint format.
- The documented limit: pre-2023 practice data isn't available from free sources.

Telemetry, circuit maps and analysis features don't exist yet. They will be added to the
real-data workflow and recorded here as they land.

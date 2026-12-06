<div align="center">

# PITWALL — F1 Telemetry Lab

**Explore real Formula 1 session data: compare drivers, overlay telemetry and see where time is gained or lost.**

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Status: pre-release](https://img.shields.io/badge/status-pre--release-orange)

</div>

> [!IMPORTANT]
> PITWALL is in early development (**v0.1 in progress**). Nothing below the roadmap is
> released yet. The first usable version is milestone **v0.2.0**. See [ROADMAP](docs/ROADMAP.md).

PITWALL is an open-source analysis tool for **historical** Formula 1 sessions. It pairs a
race-engineering workstation view (synchronised telemetry, circuit maps, lap replay)
with plain-language explanations for fans who are new to telemetry.

It is **not** a live-timing service.

## Data sources

PITWALL uses genuine data from free, community-run sources and never fabricates telemetry.

| Source | Used for | Coverage |
|---|---|---|
| [FastF1](https://github.com/theOehrly/Fast-F1) | Event schedules, Jolpica client | 2018 onward in PITWALL |
| [Jolpica-F1](https://github.com/jolpica/jolpica-f1) | Race, sprint and qualifying classifications | 1950 onward |
| [OpenF1](https://openf1.org) | Telemetry, positions, practice results, team colours | 2023 onward |

Since October 2026, most of F1's own timing data (which FastF1 reads) requires an F1TV
subscription. The public PITWALL deployment therefore uses only the free sources above.
People with their own F1TV account can run PITWALL locally in **F1TV mode** to analyse
2018–2022 telemetry. See [docs/DATA.md](docs/DATA.md).

When no backend is reachable, the web app falls back to a **clearly labelled synthetic
demo dataset**, which is never presented as real data.

## Disclaimer

PITWALL is an independent, unofficial project. It is not associated in any way with
Formula 1, the FIA, any Formula 1 team or the Formula 1 group of companies. F1, FORMULA ONE,
FORMULA 1, FIA FORMULA ONE WORLD CHAMPIONSHIP, GRAND PRIX and related marks are trade marks
of Formula One Licensing B.V.

## License

[MIT](LICENSE) © 2026 Shannon Mohr

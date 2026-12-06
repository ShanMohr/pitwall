# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Web app: Session Explorer with season calendar, a weekend strip of sessions in the
  viewer's time zone, and classification tables for practice, qualifying, sprint
  qualifying, sprint and race. URLs are shareable.
- Data-source labelling: a live/real indicator, a server wake-up state for free hosting,
  and an amber-labelled synthetic demo fallback that returns to real data automatically.
  The label follows each response's own `meta.synthetic` flag as well as the connection.
- Beginner ("Explain") and advanced modes, with plain-language explanations of each column.
- PITWALL visual identity: circuit-drawn "P" mark, favicon and design tokens.
- Synthetic demo dataset exported from the backend's synthetic mode, with CI drift checks
  for the demo data and the generated API types.
- Backend API (`/api/v1`): health, seasons, events, event and session results, with an
  OpenAPI schema and a stable error model.
- Data-provider architecture: `open` mode (FastF1 schedule, Jolpica-F1, OpenF1),
  local-only `f1tv` mode, and a labelled `synthetic` mode.
- Every response carries provenance (`meta.source`, `meta.synthetic`, attribution), and
  results name their upstream source (`data_provider`).
- Two-tier response cache with a tested TTL policy and per-key request coalescing.
- Session classification that handles every sprint format since 2021.
- CI (lint, strict typing, tests, OpenAPI drift check, Docker build and smoke test), a
  manual real-data integration workflow, and Dependabot.
- Documentation: architecture, data sources and limitations, API reference, ADRs,
  maintainer's guide.
- Repository foundation: license, contribution guidelines, code of conduct, security
  policy, issue and pull request templates, roadmap.

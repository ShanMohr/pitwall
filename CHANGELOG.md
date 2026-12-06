# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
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

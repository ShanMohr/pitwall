# ADR 0003: Address sessions by position, classify sprint formats from context

- **Status:** Accepted (2026-12-06)

## Context

Session names changed meaning across seasons:

| Season | Sprint weekend sessions (in order) |
|---|---|
| 2021 | Practice 1, Qualifying, Practice 2, **Sprint Qualifying** (= the sprint race), Race |
| 2022 | Practice 1, Qualifying, Practice 2, Sprint, Race |
| 2023 | Practice 1, Qualifying, Sprint Shootout, Sprint, Race |
| 2024+ | Practice 1, **Sprint Qualifying** (= sets the sprint grid), Sprint, Qualifying, Race |

A URL like `/sessions/sprint-qualifying` would mean different things in different years.

## Decision

- Sessions are addressed by their **position in the event (1–5)**:
  `/seasons/{year}/events/{round}/sessions/{n}/results`. Positions are unambiguous and
  match FastF1's own numeric session identifiers.
- Each session carries its **published name** (unchanged) and a normalised `kind`:
  `practice | qualifying | sprint_qualifying | sprint | race | unknown`.
- "Sprint Qualifying" is classified as `sprint` when the event has no session named
  "Sprint", otherwise as `sprint_qualifying`.

## Consequences

- Data routing uses `kind`, not names. For example, 2021 "Sprint Qualifying" correctly
  fetches the Jolpica-F1 sprint results.
- The rule is covered by unit tests for every format, and by a real-data test against the
  2021 British Grand Prix.

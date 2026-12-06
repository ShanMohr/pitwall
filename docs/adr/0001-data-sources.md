# ADR 0001: Hybrid free data sources, with F1TV mode local-only

- **Status:** Accepted (2026-12-06)
- **Deciders:** Shannon Mohr (maintainer)

## Context

The project brief called for real F1 data through FastF1. During implementation, testing
showed FastF1 3.10 attempting F1 account sign-in. Since v3.9.0, FastF1 supports sign-in
with an F1TV Access (or higher) account. That became necessary after Formula 1 added an
authentication requirement to its data APIs in October 2026. FastF1's documentation now
states that most of its data needs an active F1TV subscription.

Constraints:

- No paid subscriptions or hosting costs.
- A public live demo must be possible.
- A public server must not use one person's F1TV credentials on behalf of every visitor.

## Options considered

1. **FastF1 + F1TV only.** Full 2018+ coverage, but needs a paid subscription and can't
   back a public demo. Rejected.
2. **Free sources only** (OpenF1 + Jolpica-F1). Free and publicly deployable, but
   telemetry starts in 2023.
3. **Hybrid (chosen).** Option 2 as the default and the only public mode, plus an optional
   local `f1tv` mode for people with their own subscription.

## Decision

- Default `open` mode: FastF1 for schedules (no account needed), Jolpica-F1 for
  race/sprint/qualifying classifications, OpenF1 for practice and sprint-qualifying
  results, team colours and, from v0.2, telemetry and positions.
- `f1tv` mode: FastF1's live-timing archive with the user's own credentials, read by
  FastF1 from the environment. The app refuses to start in this mode when
  `PITWALL_PUBLIC_DEPLOYMENT=true`.
- All sources sit behind the `DataProvider` protocol, so the choice is contained to the
  data layer.

## Consequences

- Public telemetry coverage is 2023 onward. Earlier seasons offer classifications only.
  The UI states this instead of hiding it.
- PITWALL depends on two community services (Jolpica-F1, OpenF1). Aggressive caching and
  a manual-only real-data workflow keep request volume low.
- Responses record their upstream source (`data_provider`) for transparency.
- If OpenF1 changes its terms, the hybrid design lets PITWALL fall back to
  classifications-only without architectural change.

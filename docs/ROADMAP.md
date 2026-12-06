# Roadmap

Progress is tracked in [GitHub milestones](https://github.com/ShanMohr/pitwall/milestones)
and [issues](https://github.com/ShanMohr/pitwall/issues). This page records scope and order.
A feature is only ticked once it's merged, tested and verified against real data where
applicable. See [VERIFICATION.md](VERIFICATION.md).

Guiding rule: **accuracy over feature count**. A feature ships only when its numbers are
traceable to a source and its uncertainty is stated.

## v0.1.0 — Foundation

- [ ] Repository, community files, issue/PR templates
- [ ] Backend: provider architecture (open / F1TV / synthetic), caching, error model
- [ ] API: seasons, events, sessions, session results (OpenAPI documented)
- [ ] CI: lint, type-check, tests, builds. Manual real-data integration workflow
- [ ] Visual identity: logo, favicon, design tokens
- [ ] Frontend shell with real/synthetic data labelling and backend status

## v0.2.0 — MVP

- [ ] Session Explorer (season → event → session, results table, team colours)
- [ ] Lap selection (fastest valid lap or a specific lap) for 2+ drivers
- [ ] Synchronised telemetry: speed, throttle, brake (on/off), gear, RPM, DRS, delta
- [ ] Distance- and time-based comparison modes
- [ ] Interactive circuit map coloured by channel, linked to the charts
- [ ] Full-screen telemetry analysis mode
- [ ] Beginner / advanced mode with a telemetry glossary
- [ ] CSV / JSON export with source metadata
- [ ] Synthetic demo mode for the static site
- [ ] Deployment: GitHub Pages (frontend) + Render free tier (backend)

## v0.3.0 — Advanced analysis

- [ ] Lap replay and **Ghost Lap** (two drivers on one circuit)
- [ ] Race Strategy Explorer: stints, compounds, pit stops, SC/VSC, positions, weather
- [ ] **Corner Analysis**: entry, minimum and exit speed, approximate braking point
- [ ] **Theoretical Best Lap** from best valid sectors
- [ ] Performance Insights with *Measured* / *Interpretation* labels
- [ ] PNG / SVG export and **shareable comparison graphics**

## v0.4.0 — Quality

- [ ] Accessibility audit (keyboard, screen readers, colour-blind palettes)
- [ ] Performance budgets and memory profiling within Render free-tier limits
- [ ] Playwright end-to-end coverage of every interactive control
- [ ] Data validation against official classifications

## v1.0.0 — Public release

- [ ] Documentation complete, genuine screenshots and demo GIFs
- [ ] Release notes and tagged release

## After v1.0 (candidates, accuracy permitting)

- **Teammate Battle**: teammates across a weekend or season
- **Race Weekend Timeline**: practice → qualifying → race pace evolution
- **Season Trends**: driver performance across Grands Prix
- **Driver DNA**: measurable driving-pattern differences with uncertainty labels

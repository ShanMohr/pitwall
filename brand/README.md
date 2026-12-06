# PITWALL visual identity

PITWALL's identity is original and independent. It deliberately avoids Formula 1's
marks, logotype, red-and-white palette and typefaces, and must never imply official
affiliation.

## The mark

A **"P" drawn as a circuit**: the stem is the main straight, the bowl is a hairpin, and
the dot is a car on track. It points to the circuit map, the product's focal point.

| File | Use |
|---|---|
| `mark.svg` | Mark alone, transparent background |
| `favicon.svg` | App icon / favicon on a graphite tile |
| `logo-horizontal.svg` | Mark + wordmark for README headers and social cards |

The wordmark in `logo-horizontal.svg` is live text set in Barlow Semi Condensed. Convert it
to outlines before using it anywhere the font isn't installed.

Keep clear space around the mark of at least the bowl's width. Don't recolour the
mark in team colours, add effects, or place it on busy imagery.

## Colour

Every colour has a meaning. **Amber is reserved for synthetic data and is used for nothing
else**, so "this isn't real" can never be confused with an accent or a highlight.

| Token | Hex | Role |
|---|---|---|
| `graphite` | `#15171B` | App background |
| `carbon` | `#1D2026` | Panels |
| `carbon-hi` | `#252931` | Raised and hovered surfaces |
| `rail` | `#2B3038` | Grid lines, borders |
| `bone` | `#E7E9EC` | Primary text (14.8:1 on graphite) |
| `steel` | `#8A93A3` | Secondary text (5.8:1 on graphite, 4.7:1 on raised panels) |
| `signal` | `#2BD9FE` | Interaction, focus, real-data indicator (10.6:1) |
| `synthetic` | `#FFB020` | **Synthetic data only** (9.8:1 with graphite text) |
| `alert` | `#FF5D5D` | Errors |

Driver and team colours come from the data (team colours as published). Comparison views
will add a colour-blind-safe palette and line patterns, so colour is never the only way to
tell drivers apart.

## Type

| Face | Role | Why |
|---|---|---|
| **Barlow Semi Condensed** (400–700) | Interface, headings | Drawn from road-sign and pit-board lettering. Narrow enough for dense layouts |
| **Martian Mono** (400–500) | Every number: times, gaps, laps, positions | Monospaced with tabular figures, so columns of lap times line up digit by digit |

Both are licensed under the SIL Open Font License and self-hosted via `@fontsource`, so the
app makes no third-party font requests. Type follows a perfect-fourth scale (1.333).

## Voice

Plain, specific and calm, like a good race engineer on the radio. Sentence case everywhere,
no hype. Errors say what happened and what to do next. Uncertainty is stated, never hidden.

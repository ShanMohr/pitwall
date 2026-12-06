# ADR 0002: ECharts for charts, SVG for the circuit map, Canvas for replay

- **Status:** Accepted (2026-12-06)

## Context

Telemetry comparison needs several stacked charts (speed, throttle, brake, gear, RPM, DRS,
delta) that share one cursor and one zoom range, for two or more drivers, with export and
accessibility support. The brief allowed Plotly.js or Apache ECharts.

## Decision

**Apache ECharts** for charts:

- `echarts.connect` links tooltips, axis pointers and zoom across chart instances. That is
  the core interaction of the comparison view.
- Canvas rendering stays responsive with long multi-driver traces. An SVG renderer is
  available for crisp SVG export.
- Built-in `aria` support generates chart descriptions, and `decal` patterns help tell
  series apart without relying on colour alone.
- Native PNG/SVG export via `getDataURL`.
- Modular imports keep the bundle size well below a full Plotly build.

**SVG** for the circuit map: a few thousand path points, per-segment colouring, DOM hit-testing
for click-to-inspect, CSS theming, and accessible markup for corner labels.

**Canvas** for lap replay: frame-by-frame animation of multiple cars at 60 fps is cheaper
on Canvas than re-rendering SVG nodes.

## Consequences

- One shared cursor store (Zustand) drives ECharts, the SVG map and the Canvas replay.
- Chart theming lives in one ECharts theme generated from the design tokens.

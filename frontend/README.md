# PITWALL frontend

React + TypeScript (Vite), Tailwind CSS v4, TanStack Query and Zustand.

```bash
npm ci
npm run dev        # http://localhost:5173, expects the API at http://localhost:8000
```

Point it at another API with `VITE_API_BASE` (see `.env.example`). If no API answers, the
app waits for it to wake (free hosting sleeps when idle), offers the **synthetic demo**
right away, and switches to it automatically after 75 seconds. Synthetic data is always
labelled with an amber banner, and the app returns to real data as soon as the API responds.

| Script | What it does |
|---|---|
| `npm run lint` | oxlint (warnings fail) |
| `npm run typecheck` | `tsc` in strict mode |
| `npm test` | Vitest + Testing Library |
| `npm run build` | Production build into `dist/` (`BASE_PATH=/pitwall/` for GitHub Pages) |
| `npm run gen:api` | Regenerates `src/api/schema.d.ts` from `docs/openapi.json` |
| `npm run gen:demo` | Regenerates the synthetic demo files in `public/demo` from the backend |

CI fails if the generated API types or the demo dataset drift from the backend.

## Structure

```
src/
  api/          typed client, generated OpenAPI types, query hooks
  state/        connection mode (live / waking / demo), URL selection, preferences
  components/   header, calendar, weekend strip, results table, data-source notices
  lib/          formatting, defaults and glossary (pure, unit-tested)
```

The selected season, round and session live in the URL (`?season=2024&round=1&session=4`),
so every view can be shared.

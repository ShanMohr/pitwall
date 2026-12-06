import type { ReactNode } from 'react'
import type { DriverResult, SessionKind, SessionResults } from '../api/types'
import {
  MISSING,
  formatDuration,
  formatGap,
  formatPoints,
  formatRaceTime,
  gapsToFastest,
} from '../lib/format'
import { GLOSSARY, sessionIntro } from '../lib/glossary'
import { usePreferences } from '../state/preferences'

interface Column {
  key: string
  label: string
  help?: string
  numeric?: boolean
  render: (r: DriverResult, i: number) => ReactNode
}

function columnsFor(kind: SessionKind, results: DriverResult[]): Column[] {
  const pos: Column = {
    key: 'pos',
    label: 'Pos',
    help: GLOSSARY.pos,
    numeric: true,
    render: (r) => r.position ?? r.classified_position ?? MISSING,
  }
  const driver: Column = {
    key: 'driver',
    label: 'Driver',
    render: (r) => (
      <span className="flex items-baseline gap-2">
        <span className="num w-8 shrink-0 text-xs text-steel">{r.driver_number}</span>
        <span className="font-semibold">{r.full_name || r.abbreviation}</span>
        <span className="num hidden text-xs text-steel sm:inline">{r.abbreviation}</span>
      </span>
    ),
  }
  const team: Column = { key: 'team', label: 'Team', render: (r) => <span className="text-steel">{r.team_name}</span> }
  const laps: Column = { key: 'laps', label: 'Laps', help: GLOSSARY.laps, numeric: true, render: (r) => r.laps ?? MISSING }

  if (kind === 'practice') {
    const gaps = gapsToFastest(results.map((r) => r.best_lap_ms))
    return [
      pos,
      driver,
      team,
      { key: 'best', label: 'Best lap', help: GLOSSARY.bestLap, numeric: true, render: (r) => formatDuration(r.best_lap_ms) },
      { key: 'gap', label: 'Gap', help: GLOSSARY.gap, numeric: true, render: (_r, i) => (gaps[i] === 0 ? MISSING : formatGap(gaps[i])) },
      laps,
    ]
  }
  if (kind === 'qualifying' || kind === 'sprint_qualifying') {
    const help = kind === 'qualifying' ? GLOSSARY.q : GLOSSARY.sq
    const stage = (label: string, pick: (r: DriverResult) => number | null): Column => ({
      key: label,
      label,
      help,
      numeric: true,
      render: (r) => formatDuration(pick(r)),
    })
    // Sprint-qualifying stages are officially named SQ1, SQ2 and SQ3.
    const p = kind === 'qualifying' ? 'Q' : 'SQ'
    return [
      pos,
      driver,
      team,
      stage(`${p}1`, (r) => r.q1_ms),
      stage(`${p}2`, (r) => r.q2_ms),
      stage(`${p}3`, (r) => r.q3_ms),
    ]
  }
  if (kind === 'race' || kind === 'sprint') {
    return [
      pos,
      driver,
      team,
      { key: 'grid', label: 'Grid', help: GLOSSARY.grid, numeric: true, render: (r) => (r.grid_position ? r.grid_position : MISSING) },
      laps,
      { key: 'time', label: 'Time / gap', help: GLOSSARY.raceTime, numeric: true, render: (r) => formatRaceTime(r.time_ms, r.position) },
      { key: 'status', label: 'Status', help: GLOSSARY.status, render: (r) => <span className="text-steel">{r.status || MISSING}</span> },
      { key: 'pts', label: 'Pts', help: GLOSSARY.points, numeric: true, render: (r) => formatPoints(r.points) },
    ]
  }
  return [pos, driver, team]
}

export function ResultsTable({ data }: { data: SessionResults }) {
  const experience = usePreferences((s) => s.experience)
  const columns = columnsFor(data.session.kind, data.results)
  const anyColour = data.results.some((r) => r.team_color)
  const intro = sessionIntro(data.session.kind)

  return (
    <section aria-labelledby="results-title">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 id="results-title" className="text-xl font-semibold">
          {data.session.name} classification
        </h2>
        <p className="text-xs text-steel">Source: {data.data_provider}</p>
      </div>
      {experience === 'beginner' && intro && <p className="mt-1 max-w-[72ch] text-sm text-steel">{intro}</p>}
      {!anyColour && (
        <p className="mt-1 text-xs text-steel">Team colours aren't published in PITWALL's free sources for this season.</p>
      )}

      <div className="mt-3 overflow-x-auto rounded-sm border border-rail bg-carbon">
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr className="border-b border-rail text-left text-xs text-steel">
              <th scope="col" className="w-1 p-0">
                <span className="sr-only">Team colour</span>
              </th>
              {columns.map((c) => (
                <th key={c.key} scope="col" className={`px-3 py-2 font-medium ${c.numeric ? 'text-right' : ''}`}>
                  {c.help ? (
                    <abbr title={c.help} className="cursor-help no-underline decoration-dotted underline-offset-2 hover:underline">
                      {c.label}
                    </abbr>
                  ) : (
                    c.label
                  )}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.results.map((r, i) => (
              <tr key={`${r.driver_number}-${i}`} className="border-b border-rail/60 last:border-0 hover:bg-carbon-hi">
                <td className="p-0">
                  <span
                    className="block h-9 w-1"
                    style={{ background: r.team_color ? `#${r.team_color}` : 'var(--color-rail)' }}
                    aria-hidden="true"
                  />
                </td>
                {columns.map((c) => (
                  <td key={c.key} className={`px-3 py-2 whitespace-nowrap ${c.numeric ? 'num text-right' : ''}`}>
                    {c.render(r, i)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {experience === 'beginner' && (
        <dl className="mt-3 grid max-w-[72ch] gap-x-4 gap-y-1 text-xs text-steel sm:grid-cols-[auto_1fr]">
          {columns
            .filter((c) => c.help && !/^S?Q[23]$/.test(c.key))
            .map((c) => (
              <div key={c.key} className="contents">
                <dt className="font-semibold text-bone">
                  {/^S?Q1$/.test(c.key) ? `${c.label}, ${c.label.replace('1', '2')}, ${c.label.replace('1', '3')}` : c.label}
                </dt>
                <dd>{c.help}</dd>
              </div>
            ))}
        </dl>
      )}
    </section>
  )
}

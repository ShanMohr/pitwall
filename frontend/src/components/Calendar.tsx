import type { EventSummary } from '../api/types'

const isSprintWeekend = (e: EventSummary) => e.sessions.some((s) => s.kind === 'sprint')

function shortDate(iso: string | null) {
  if (!iso) return ''
  return new Intl.DateTimeFormat(undefined, { day: 'numeric', month: 'short', timeZone: 'UTC' }).format(
    new Date(iso),
  )
}

interface Props {
  events: EventSummary[]
  round: number | null
  onRound: (round: number) => void
}

/** Season calendar. A list on wide screens, a select on narrow ones. Rounds are a real sequence. */
export function Calendar({ events, round, onRound }: Props) {
  return (
    <>
      <label className="flex flex-col gap-1 text-sm text-steel lg:hidden">
        Grand Prix
        <select
          className="rounded-sm border border-rail bg-carbon px-2 py-2 text-base text-bone"
          value={round ?? ''}
          onChange={(e) => onRound(Number(e.target.value))}
        >
          {events.map((e) => (
            <option key={e.round} value={e.round}>
              Round {e.round}: {e.name}
            </option>
          ))}
        </select>
      </label>
      <nav aria-label="Season calendar" className="hidden lg:block">
        <ol className="space-y-px">
          {events.map((e) => {
            const active = e.round === round
            const upcoming = !e.sessions.some((s) => s.has_started)
            return (
              <li key={e.round}>
                <button
                  type="button"
                  onClick={() => onRound(e.round)}
                  aria-current={active ? 'true' : undefined}
                  className={`grid w-full grid-cols-[2.25rem_1fr_auto] items-baseline gap-x-2 border-l-2 px-3 py-2 text-left ${
                    active
                      ? 'border-signal bg-carbon-hi text-bone'
                      : 'border-transparent text-steel hover:bg-carbon hover:text-bone'
                  }`}
                >
                  <span className="num text-xs">{String(e.round).padStart(2, '0')}</span>
                  <span className={`truncate text-base ${active ? 'font-semibold' : ''} ${upcoming ? 'opacity-60' : ''}`}>
                    {e.name.replace(/ Grand Prix$/, '')}
                    {isSprintWeekend(e) && (
                      <span className="ml-2 rounded-sm border border-rail px-1 text-xs font-medium text-steel">Sprint</span>
                    )}
                  </span>
                  <span className="num text-xs">{shortDate(e.date_utc)}</span>
                </button>
              </li>
            )
          })}
        </ol>
      </nav>
    </>
  )
}

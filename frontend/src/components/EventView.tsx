import type { EventSummary } from '../api/types'
import { sessionsByDay } from '../lib/defaults'

const KIND_LABEL: Record<string, string> = {
  practice: 'Practice',
  qualifying: 'Qualifying',
  sprint_qualifying: 'Sprint qualifying',
  sprint: 'Sprint',
  race: 'Race',
  unknown: 'Session',
}

function time(iso: string | null) {
  if (!iso) return 'TBC'
  return new Intl.DateTimeFormat(undefined, { hour: '2-digit', minute: '2-digit' }).format(new Date(iso))
}

/** Viewer's time-zone abbreviation, resolved once at load. */
const ZONE = new Intl.DateTimeFormat(undefined, { timeZoneName: 'short' })
  .formatToParts(new Date())
  .find((p) => p.type === 'timeZoneName')?.value

interface Props {
  event: EventSummary
  session: number | null
  onSession: (n: number) => void
}

export function EventHeader({ event }: { event: EventSummary }) {
  return (
    <div>
      <p className="text-sm text-steel">
        Round <span className="num">{event.round}</span> in {event.location}, {event.country}
      </p>
      <h1 className="mt-1 text-3xl leading-[1.05] font-bold tracking-tight text-balance sm:text-[3.6rem]">
        {event.name}
      </h1>
      {event.official_name && <p className="mt-2 max-w-[70ch] text-sm text-steel">{event.official_name}</p>}
    </div>
  )
}

/**
 * The race weekend as a timing schedule: sessions grouped by local day, each one a tab.
 * Future sessions stay visible but can't be opened.
 */
export function WeekendStrip({ event, session, onSession }: Props) {
  const days = sessionsByDay(event.sessions)
  return (
    <div>
      <div role="tablist" aria-label="Sessions" className="grid gap-px overflow-hidden rounded-sm border border-rail bg-rail sm:grid-flow-col sm:auto-cols-fr">
        {days.map((day) => (
          <div key={day.day} className="flex flex-col bg-graphite">
            <div className="border-b border-rail px-3 py-1.5 text-xs font-medium text-steel">{day.day}</div>
            <div className="flex flex-1">
              {day.sessions.map((s) => {
                const active = s.number === session
                return (
                  <button
                    key={s.number}
                    type="button"
                    role="tab"
                    aria-selected={active}
                    disabled={!s.has_started}
                    onClick={() => onSession(s.number)}
                    title={s.has_started ? undefined : 'This session has not taken place yet'}
                    className={`relative flex-1 px-3 py-3 text-left transition-colors disabled:cursor-not-allowed ${
                      active ? 'bg-carbon-hi' : 'hover:bg-carbon disabled:hover:bg-transparent'
                    }`}
                  >
                    {active && <span className="absolute inset-x-0 top-0 h-0.5 bg-signal" aria-hidden="true" />}
                    <span className={`block text-lg leading-tight font-semibold ${s.has_started ? '' : 'text-steel'}`}>
                      {s.name}
                    </span>
                    <span className="num mt-1 block text-xs text-steel">
                      {s.has_started ? time(s.start_utc) : `Upcoming, ${time(s.start_utc)}`}
                    </span>
                    <span className="sr-only">{KIND_LABEL[s.kind]}</span>
                  </button>
                )
              })}
            </div>
          </div>
        ))}
      </div>
      {ZONE && <p className="mt-1.5 text-xs text-steel">Times shown in your time zone ({ZONE}).</p>}
    </div>
  )
}

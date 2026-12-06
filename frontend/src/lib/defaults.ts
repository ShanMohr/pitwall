import type { EventSummary, Season } from '../api/types'

/** Newest season in the list (the API returns newest first). */
export function defaultSeason(seasons: Season[]): number | null {
  return seasons[0]?.year ?? null
}

/** The latest event that has at least one session underway or finished, else the first. */
export function defaultRound(events: EventSummary[]): number | null {
  const started = events.filter((e) => e.sessions.some((s) => s.has_started))
  return (started.at(-1) ?? events[0])?.round ?? null
}

/** The latest started session of an event (usually the race), else the first session. */
export function defaultSession(event: EventSummary | undefined): number | null {
  if (!event) return null
  const started = event.sessions.filter((s) => s.has_started)
  return (started.at(-1) ?? event.sessions[0])?.number ?? null
}

/** Group sessions by the viewer's local calendar day, for the weekend strip. */
export function sessionsByDay<T extends { start_utc: string | null }>(
  sessions: T[],
  locale?: string,
): { day: string; sessions: T[] }[] {
  const fmt = new Intl.DateTimeFormat(locale, { weekday: 'long', day: 'numeric', month: 'short' })
  const groups: { day: string; sessions: T[] }[] = []
  for (const s of sessions) {
    const day = s.start_utc ? fmt.format(new Date(s.start_utc)) : 'Date to be confirmed'
    const last = groups.at(-1)
    if (last && last.day === day) last.sessions.push(s)
    else groups.push({ day, sessions: [s] })
  }
  return groups
}

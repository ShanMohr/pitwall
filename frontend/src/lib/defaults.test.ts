import { describe, expect, it } from 'vitest'
import type { EventSummary, SessionSummary } from '../api/types'
import { parseSelection } from '../state/selection'
import { defaultRound, defaultSeason, defaultSession, sessionsByDay } from './defaults'

const session = (number: number, has_started: boolean, start_utc: string | null = null): SessionSummary => ({
  number,
  name: `S${number}`,
  kind: 'practice',
  start_utc,
  has_started,
})

const event = (round: number, sessions: SessionSummary[]): EventSummary => ({
  round,
  name: `Synthetic Event ${round}`,
  official_name: '',
  country: 'Synthetica',
  location: 'Demo',
  event_format: 'conventional',
  date_utc: null,
  telemetry_available: true,
  sessions,
})

describe('defaults', () => {
  it('picks the newest season', () => {
    expect(defaultSeason([{ year: 2026, telemetry_available: true }, { year: 2025, telemetry_available: true }])).toBe(2026)
    expect(defaultSeason([])).toBeNull()
  })

  it('picks the latest event that has started', () => {
    const events = [event(1, [session(1, true)]), event(2, [session(1, true)]), event(3, [session(1, false)])]
    expect(defaultRound(events)).toBe(2)
  })

  it('falls back to the first event before the season starts', () => {
    expect(defaultRound([event(1, [session(1, false)]), event(2, [session(1, false)])])).toBe(1)
  })

  it('picks the latest started session', () => {
    expect(defaultSession(event(1, [session(1, true), session(2, true), session(3, false)]))).toBe(2)
    expect(defaultSession(undefined)).toBeNull()
  })

  it('groups sessions by local day', () => {
    const groups = sessionsByDay(
      [
        session(1, true, '2024-02-29T11:30:00Z'),
        session(2, true, '2024-02-29T15:00:00Z'),
        session(3, true, '2024-03-01T12:30:00Z'),
        session(4, false, null),
      ],
      'en-GB',
    )
    expect(groups.map((g) => g.sessions.length)).toEqual([2, 1, 1])
    expect(groups.at(-1)?.day).toBe('Date to be confirmed')
  })
})

describe('URL selection', () => {
  it('parses numeric params and ignores junk', () => {
    expect(parseSelection('?season=2024&round=1&session=4')).toEqual({ season: 2024, round: 1, session: 4 })
    expect(parseSelection('?season=abc&round=-1')).toEqual({ season: null, round: null, session: null })
  })
})

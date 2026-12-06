import { useEffect } from 'react'
import { useEvents, useSeasons, useSessionResults } from './api/queries'
import { Calendar } from './components/Calendar'
import { ConnectionBanner } from './components/DataSource'
import { EventHeader, WeekendStrip } from './components/EventView'
import { Footer } from './components/Footer'
import { Header } from './components/Header'
import { ResultsTable } from './components/ResultsTable'
import { ErrorPanel, LoadingRows } from './components/StatePanel'
import { defaultRound, defaultSeason, defaultSession } from './lib/defaults'
import { useConnection } from './state/connection'
import { useSelection } from './state/selection'
import { useConnectionMonitor } from './state/useConnectionMonitor'

export default function App() {
  useConnectionMonitor()
  const mode = useConnection((s) => s.mode)
  const [sel, setSel] = useSelection()

  const seasons = useSeasons()
  const seasonList = seasons.data?.data
  const seasonValid = sel.season !== null && seasonList?.some((s) => s.year === sel.season)
  const season = seasonValid ? sel.season : null

  const events = useEvents(season)
  const eventList = events.data?.data
  const event = eventList?.find((e) => e.round === sel.round)

  const sessionValid = event?.sessions.some((s) => s.number === sel.session && s.has_started)
  const session = sessionValid ? sel.session : null
  const results = useSessionResults(season, event ? event.round : null, session)

  // Fill in sensible defaults (latest season, latest event, latest session) without adding
  // history entries, and repair selections that don't exist in the current data source.
  useEffect(() => {
    if (seasonList && !seasonValid) setSel({ season: defaultSeason(seasonList), round: null, session: null }, 'replace')
  }, [seasonList, seasonValid, setSel])
  useEffect(() => {
    if (eventList && !event) setSel({ round: defaultRound(eventList), session: null }, 'replace')
  }, [eventList, event, setSel])
  useEffect(() => {
    if (event && !sessionValid) setSel({ session: defaultSession(event) }, 'replace')
  }, [event, sessionValid, setSel])

  const latestMeta = results.data?.meta ?? events.data?.meta ?? seasons.data?.meta
  const connecting = mode === 'probing' || mode === 'waking'
  const syntheticPayload = latestMeta?.synthetic === true

  return (
    <div className="flex min-h-dvh flex-col">
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:bg-carbon focus:p-3">
        Skip to content
      </a>
      <ConnectionBanner syntheticPayload={syntheticPayload} />
      <Header
        seasons={seasonList}
        season={season}
        syntheticPayload={syntheticPayload}
        onSeason={(y) => setSel({ season: y, round: null, session: null })}
      />

      <div className="mx-auto grid w-full max-w-[1600px] flex-1 gap-6 px-4 py-6 sm:px-6 lg:grid-cols-[17rem_1fr] lg:gap-10">
        <aside className="lg:sticky lg:top-24 lg:max-h-[calc(100dvh-7rem)] lg:overflow-y-auto">
          {eventList ? (
            <Calendar events={eventList} round={event?.round ?? null} onRound={(r) => setSel({ round: r, session: null })} />
          ) : events.error ? null : (
            <LoadingRows rows={10} label="Loading calendar" />
          )}
        </aside>

        <main id="main" className="min-w-0 space-y-8">
          {connecting && !seasons.data && <LoadingRows rows={6} label="Connecting to the data server" />}
          {seasons.error && <ErrorPanel error={seasons.error} onRetry={() => void seasons.refetch()} />}
          {events.error && <ErrorPanel error={events.error} onRetry={() => void events.refetch()} />}

          {event && (
            <>
              <EventHeader event={event} />
              <WeekendStrip event={event} session={session} onSession={(n) => setSel({ session: n })} />
              {!event.sessions.some((s) => s.has_started) ? (
                <p className="text-steel">This event hasn't started yet. Results appear here after each session.</p>
              ) : results.isPending ? (
                <LoadingRows label="Loading results" />
              ) : results.error ? (
                <ErrorPanel error={results.error} onRetry={() => void results.refetch()} />
              ) : results.data ? (
                <ResultsTable data={results.data.data} />
              ) : null}
            </>
          )}
        </main>
      </div>
      <Footer meta={latestMeta} />
    </div>
  )
}

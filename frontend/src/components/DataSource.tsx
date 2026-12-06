import { useEffect, useState } from 'react'
import { useConnection } from '../state/connection'
import { WAKE_TIMEOUT_MS } from '../state/useConnectionMonitor'

/** Compact indicator in the header. Synthetic is amber and labelled in words, never by colour alone. */
export function DataBadge({ syntheticPayload = false }: { syntheticPayload?: boolean }) {
  const connection = useConnection((s) => s.mode)
  // A live server can itself run in synthetic mode; the payload's own flag wins.
  const mode = connection === 'live' && syntheticPayload ? 'demo' : connection
  const styles = {
    probing: { dot: 'bg-steel animate-pulse', text: 'Connecting', tone: 'text-steel' },
    waking: { dot: 'bg-steel animate-pulse', text: 'Starting server', tone: 'text-steel' },
    live: { dot: 'bg-signal', text: 'Real data', tone: 'text-bone' },
    demo: { dot: 'bg-synthetic', text: 'Synthetic demo', tone: 'text-synthetic' },
  }[mode]
  return (
    <span
      role="status"
      className={`inline-flex items-center gap-2 rounded-full border border-rail bg-carbon px-3 py-1 text-sm font-semibold ${styles.tone}`}
    >
      <span className={`size-2 rounded-full ${styles.dot}`} aria-hidden="true" />
      {styles.text}
    </span>
  )
}

function useSecondsSince(since: number | null) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    if (since === null) return
    const t = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(t)
  }, [since])
  return since === null ? 0 : Math.max(0, Math.floor((now - since) / 1000))
}

/** Full-width notices about the data source. These sit above everything else. */
export function ConnectionBanner({ syntheticPayload = false }: { syntheticPayload?: boolean }) {
  const { mode, wakingSince, demoReason, restoredAt, setDemo, dismissRestored } = useConnection()
  const waited = useSecondsSince(mode === 'waking' ? wakingSince : null)

  if (mode === 'live' && syntheticPayload) {
    return (
      <div role="alert" className="flex flex-wrap items-center gap-x-4 gap-y-1 border-b-2 border-synthetic bg-synthetic px-4 py-2 text-graphite sm:px-6">
        <strong className="text-base font-bold">Synthetic data</strong>
        <span className="text-sm font-medium">
          This server is running in synthetic mode. Everything shown is invented for testing. It is not real Formula 1 data.
        </span>
      </div>
    )
  }

  if (mode === 'demo') {
    return (
      <div
        role="alert"
        className="flex flex-wrap items-center gap-x-4 gap-y-1 border-b-2 border-synthetic bg-synthetic px-4 py-2 text-graphite sm:px-6"
      >
        <strong className="text-base font-bold">Synthetic demo data</strong>
        <span className="text-sm font-medium">
          Everything shown is invented for demonstration. It is not real Formula 1 data.
          {demoReason === 'unreachable'
            ? ' The PITWALL server is unavailable; real data returns automatically when it responds.'
            : ' Real data returns automatically when the server responds.'}
        </span>
      </div>
    )
  }

  if (mode === 'waking') {
    const remaining = Math.max(0, Math.ceil(WAKE_TIMEOUT_MS / 1000) - waited)
    return (
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 border-b border-rail bg-carbon px-4 py-2.5 sm:px-6">
        <span className="size-2 animate-pulse rounded-full bg-signal" aria-hidden="true" />
        <p className="text-sm text-bone" aria-live="polite">
          Starting the data server. Free hosting sleeps when idle and takes about a minute to wake.
          <span className="num ml-2 text-xs text-steel">{waited}s</span>
        </p>
        <button
          type="button"
          onClick={() => setDemo('chosen')}
          className="rounded-sm border border-synthetic/60 px-3 py-1 text-sm font-semibold text-synthetic hover:bg-synthetic/10"
        >
          Explore the synthetic demo now
        </button>
        <span className="text-xs text-steel">Switching to the demo automatically in {remaining}s</span>
      </div>
    )
  }

  if (mode === 'live' && restoredAt !== null) {
    return (
      <div className="flex items-center gap-4 border-b border-signal/40 bg-carbon px-4 py-2 sm:px-6" role="status">
        <span className="size-2 rounded-full bg-signal" aria-hidden="true" />
        <p className="text-sm">The server is back. You're now viewing real data.</p>
        <button type="button" onClick={dismissRestored} className="ml-auto text-sm text-steel underline-offset-2 hover:underline">
          Dismiss
        </button>
      </div>
    )
  }
  return null
}

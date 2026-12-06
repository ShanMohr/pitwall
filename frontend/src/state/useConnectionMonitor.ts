import { useQueryClient } from '@tanstack/react-query'
import { useEffect } from 'react'
import { checkHealth } from '../api/client'
import { useConnection } from './connection'

/** How long to wait for a sleeping free-tier server before switching to the demo. */
export const WAKE_TIMEOUT_MS = 75_000
const WAKING_POLL_MS = 5_000
const DEMO_POLL_MS = 30_000
const LIVE_POLL_MS = 120_000

/**
 * Keeps `useConnection` in step with the API. Real data always wins: while the demo is
 * showing we keep probing, and switch back as soon as the server answers.
 */
export function useConnectionMonitor() {
  const mode = useConnection((s) => s.mode)
  const queryClient = useQueryClient()

  useEffect(() => {
    let cancelled = false
    let timer: ReturnType<typeof setTimeout> | undefined

    const tick = async () => {
      const state = useConnection.getState()
      const healthy = (await checkHealth()) !== null
      if (cancelled) return
      if (healthy) {
        if (state.mode !== 'live') {
          state.setLive()
          // Drop anything fetched in another mode so nothing synthetic lingers.
          queryClient.removeQueries()
        }
      } else if (state.mode === 'probing' || state.mode === 'live') {
        state.setWaking()
      } else if (state.mode === 'waking') {
        const since = state.wakingSince ?? Date.now()
        if (Date.now() - since > WAKE_TIMEOUT_MS) {
          state.setDemo('unreachable')
          queryClient.removeQueries()
        }
      }
      const next = useConnection.getState().mode
      const delay =
        next === 'live' ? LIVE_POLL_MS : next === 'demo' ? DEMO_POLL_MS : WAKING_POLL_MS
      timer = setTimeout(tick, delay)
    }

    void tick()
    return () => {
      cancelled = true
      if (timer) clearTimeout(timer)
    }
    // Restart the loop whenever the mode changes so the poll interval follows it.
  }, [mode, queryClient])
}

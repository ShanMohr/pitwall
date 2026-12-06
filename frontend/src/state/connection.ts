import { create } from 'zustand'

/**
 * Where data comes from right now.
 *
 * - `probing`: first health check in flight.
 * - `live`:    the API answered; everything shown is real data.
 * - `waking`:  the API didn't answer. On Render's free tier a sleeping server takes about
 *              a minute to start, so we keep trying and offer the demo meanwhile.
 * - `demo`:    the bundled SYNTHETIC dataset is shown, with an unmissable label.
 *              We keep checking the API and return to real data as soon as it answers.
 */
export type ConnectionMode = 'probing' | 'live' | 'waking' | 'demo'

interface ConnectionState {
  mode: ConnectionMode
  wakingSince: number | null
  demoReason: 'unreachable' | 'chosen' | null
  restoredAt: number | null
  setLive: () => void
  setWaking: () => void
  setDemo: (reason: 'unreachable' | 'chosen') => void
  dismissRestored: () => void
}

export const useConnection = create<ConnectionState>((set, get) => ({
  mode: 'probing',
  wakingSince: null,
  demoReason: null,
  restoredAt: null,
  setLive: () =>
    set({
      mode: 'live',
      wakingSince: null,
      demoReason: null,
      restoredAt: get().mode === 'demo' ? Date.now() : null,
    }),
  setWaking: () => {
    const { mode, wakingSince } = get()
    if (mode === 'demo') return
    set({ mode: 'waking', wakingSince: wakingSince ?? Date.now() })
  },
  setDemo: (reason) => set({ mode: 'demo', demoReason: reason, wakingSince: null }),
  dismissRestored: () => set({ restoredAt: null }),
}))

export const isSyntheticMode = (mode: ConnectionMode) => mode === 'demo'

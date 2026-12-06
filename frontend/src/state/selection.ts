import { useCallback, useSyncExternalStore } from 'react'

/**
 * The current season / round / session lives in the URL query string so any view can be
 * bookmarked or shared: `?season=2024&round=1&session=4`.
 */
export interface Selection {
  season: number | null
  round: number | null
  session: number | null
}

const KEYS = ['season', 'round', 'session'] as const

function parse(search: string): Selection {
  const p = new URLSearchParams(search)
  const num = (k: string) => {
    const v = p.get(k)
    if (v === null || !/^\d+$/.test(v)) return null
    return Number(v)
  }
  return { season: num('season'), round: num('round'), session: num('session') }
}

let cache: { search: string; value: Selection } | null = null
function snapshot(): Selection {
  const search = window.location.search
  if (!cache || cache.search !== search) cache = { search, value: parse(search) }
  return cache.value
}

const listeners = new Set<() => void>()
function subscribe(fn: () => void) {
  listeners.add(fn)
  window.addEventListener('popstate', fn)
  return () => {
    listeners.delete(fn)
    window.removeEventListener('popstate', fn)
  }
}

export function writeSelection(next: Selection, mode: 'push' | 'replace' = 'push') {
  const p = new URLSearchParams(window.location.search)
  for (const k of KEYS) {
    const v = next[k]
    if (v === null) p.delete(k)
    else p.set(k, String(v))
  }
  const qs = p.toString()
  const url = `${window.location.pathname}${qs ? `?${qs}` : ''}${window.location.hash}`
  if (mode === 'push') window.history.pushState(null, '', url)
  else window.history.replaceState(null, '', url)
  listeners.forEach((fn) => fn())
}

export function useSelection(): [Selection, (next: Partial<Selection>, mode?: 'push' | 'replace') => void] {
  const value = useSyncExternalStore(subscribe, snapshot, snapshot)
  const update = useCallback(
    (next: Partial<Selection>, mode: 'push' | 'replace' = 'push') =>
      writeSelection({ ...snapshot(), ...next }, mode),
    [],
  )
  return [value, update]
}

export const parseSelection = parse

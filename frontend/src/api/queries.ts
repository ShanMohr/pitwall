import { useQuery } from '@tanstack/react-query'
import { useConnection } from '../state/connection'
import { ApiError, getJson } from './client'
import type { EventSummary, Season, SessionResults } from './types'

function useApi<T>(path: string | null) {
  const mode = useConnection((s) => s.mode)
  const ready = mode === 'live' || mode === 'demo'
  return useQuery({
    // The mode is part of the key: real and synthetic responses never share a cache entry.
    queryKey: ['api', mode, path],
    queryFn: ({ signal }) => getJson<T>(path as string, signal),
    enabled: ready && path !== null,
    staleTime: 5 * 60_000,
    retry: (count, err) =>
      count < 1 && !(err instanceof ApiError && err.status >= 400 && err.status < 500),
  })
}

export const useSeasons = () => useApi<Season[]>('/api/v1/seasons')

export const useEvents = (year: number | null) =>
  useApi<EventSummary[]>(year === null ? null : `/api/v1/seasons/${year}/events`)

export const useSessionResults = (year: number | null, round: number | null, session: number | null) =>
  useApi<SessionResults>(
    year === null || round === null || session === null
      ? null
      : `/api/v1/seasons/${year}/events/${round}/sessions/${session}/results`,
  )

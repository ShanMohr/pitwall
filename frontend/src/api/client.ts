import { useConnection } from '../state/connection'
import type { Envelope, Health } from './types'

export const API_BASE: string = (import.meta.env.VITE_API_BASE as string | undefined) ?? 'http://localhost:8000'

export class ApiError extends Error {
  readonly code: string
  readonly status: number

  constructor(code: string, message: string, status: number) {
    super(message)
    this.code = code
    this.status = status
  }
}

const REQUEST_TIMEOUT_MS = 45_000 // first loads may wait on an upstream data source

async function fetchWithTimeout(url: string, ms: number, signal?: AbortSignal) {
  const timeout = AbortSignal.timeout(ms)
  const combined = signal ? AbortSignal.any([signal, timeout]) : timeout
  return fetch(url, { signal: combined, headers: { Accept: 'application/json' } })
}

/** Path of the bundled synthetic response for an API path. */
export function demoUrl(path: string): string {
  return `${import.meta.env.BASE_URL}demo${path}.json`
}

async function parseError(res: Response): Promise<ApiError> {
  try {
    const body = (await res.json()) as { error?: { code?: string; message?: string } }
    if (body.error?.code) return new ApiError(body.error.code, body.error.message ?? '', res.status)
  } catch {
    /* not JSON */
  }
  return new ApiError('HTTP_ERROR', `The server responded with HTTP ${res.status}.`, res.status)
}

/**
 * GET an API path. In demo mode the bundled synthetic file is read instead. Responses
 * carry `meta.synthetic`, so the UI labels data from the response itself, not only from
 * the connection mode.
 */
export async function getJson<T>(path: string, signal?: AbortSignal): Promise<Envelope<T>> {
  const { mode, setWaking } = useConnection.getState()

  if (mode === 'demo') {
    const res = await fetch(demoUrl(path), { signal })
    if (!res.ok) {
      throw new ApiError(
        'DEMO_NOT_AVAILABLE',
        'This view is not part of the synthetic demo. Real data will load when the server is back.',
        404,
      )
    }
    return (await res.json()) as Envelope<T>
  }

  let res: Response
  try {
    res = await fetchWithTimeout(`${API_BASE}${path}`, REQUEST_TIMEOUT_MS, signal)
  } catch (err) {
    if (signal?.aborted) throw err
    setWaking()
    throw new ApiError('NETWORK', 'The PITWALL server could not be reached.', 0)
  }
  if (!res.ok) throw await parseError(res)
  return (await res.json()) as Envelope<T>
}

export async function checkHealth(timeoutMs = 6_000): Promise<Health | null> {
  try {
    const res = await fetchWithTimeout(`${API_BASE}/api/v1/health`, timeoutMs)
    if (!res.ok) return null
    return (await res.json()) as Health
  } catch {
    return null
  }
}

import { ApiError } from '../api/client'

const MESSAGES: Record<string, string> = {
  SESSION_NOT_STARTED: 'This session has not taken place yet.',
  DATA_UNAVAILABLE: 'This data is not available from PITWALL’s data sources.',
  SEASON_OUT_OF_RANGE: 'This season is outside the range PITWALL supports.',
  EVENT_NOT_FOUND: 'That event does not exist in this season.',
  SESSION_NOT_FOUND: 'That session does not exist for this event.',
  UPSTREAM_RATE_LIMITED: 'A data source asked PITWALL to slow down. Try again in about 30 seconds.',
  UPSTREAM_UNAVAILABLE: 'A data source could not be reached. Try again shortly.',
  NETWORK: 'The PITWALL server could not be reached.',
}

export function ErrorPanel({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const api = error instanceof ApiError ? error : null
  const headline = (api && MESSAGES[api.code]) ?? 'Something went wrong while loading this view.'
  const transient = api ? ['UPSTREAM_RATE_LIMITED', 'UPSTREAM_UNAVAILABLE', 'NETWORK', 'HTTP_ERROR'].includes(api.code) : true
  return (
    <div role="alert" className="border-l-2 border-alert bg-carbon px-5 py-4">
      <p className="text-lg font-semibold">{headline}</p>
      {api?.message && api.message !== headline && <p className="mt-1 text-sm text-steel">{api.message}</p>}
      {transient && onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="mt-3 rounded-sm border border-rail px-3 py-1.5 text-sm font-semibold hover:border-signal hover:text-signal"
        >
          Try again
        </button>
      )}
    </div>
  )
}

export function LoadingRows({ rows = 8, label }: { rows?: number; label: string }) {
  return (
    <div role="status" aria-label={label} className="space-y-1.5">
      {Array.from({ length: rows }, (_, i) => (
        <div key={i} className="h-9 animate-pulse rounded-sm bg-carbon" style={{ opacity: 1 - i * 0.08 }} />
      ))}
      <span className="sr-only">{label}</span>
    </div>
  )
}

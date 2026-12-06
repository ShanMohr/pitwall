/**
 * Display formatting. Inputs are integer milliseconds from the API; `null` means the value
 * was not published, and is rendered as an em dash, never as zero.
 */

export const MISSING = '—'

/** 89179 → "1:29.179"; 5504742 → "1:31:44.742". */
export function formatDuration(ms: number | null | undefined): string {
  if (ms == null || !Number.isFinite(ms) || ms < 0) return MISSING
  const totalMs = Math.round(ms)
  const millis = totalMs % 1000
  const totalSeconds = Math.floor(totalMs / 1000)
  const seconds = totalSeconds % 60
  const totalMinutes = Math.floor(totalSeconds / 60)
  const minutes = totalMinutes % 60
  const hours = Math.floor(totalMinutes / 60)
  const mmm = String(millis).padStart(3, '0')
  const ss = String(seconds).padStart(2, '0')
  if (hours > 0) return `${hours}:${String(minutes).padStart(2, '0')}:${ss}.${mmm}`
  if (totalMinutes > 0) return `${minutes}:${ss}.${mmm}`
  return `${seconds}.${mmm}`
}

/** Signed gap: 123 → "+0.123", 61234 → "+1:01.234". */
export function formatGap(ms: number | null | undefined): string {
  if (ms == null || !Number.isFinite(ms)) return MISSING
  if (ms === 0) return '0.000'
  const sign = ms > 0 ? '+' : '−'
  return sign + formatDuration(Math.abs(ms))
}

/**
 * Gaps to the fastest time in a list. Drivers without a time get `null`.
 * Pure calculation, covered by unit tests.
 */
export function gapsToFastest(times: (number | null)[]): (number | null)[] {
  const valid = times.filter((t): t is number => t != null)
  if (valid.length === 0) return times.map(() => null)
  const best = Math.min(...valid)
  return times.map((t) => (t == null ? null : t - best))
}

/**
 * Race/sprint `time_ms` follows the official classification: winner's total time,
 * then each finisher's gap to the winner as published.
 */
export function formatRaceTime(timeMs: number | null, position: number | null): string {
  if (timeMs == null) return MISSING
  return position === 1 ? formatDuration(timeMs) : formatGap(timeMs)
}

export function formatPoints(points: number | null): string {
  if (points == null) return MISSING
  return Number.isInteger(points) ? String(points) : points.toFixed(1)
}

/** Session start in the viewer's locale and time zone, with the zone shown. */
export function formatSessionStart(iso: string | null, locale?: string): string {
  if (!iso) return 'Time to be confirmed'
  const d = new Date(iso)
  return new Intl.DateTimeFormat(locale, {
    weekday: 'short',
    day: 'numeric',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
    timeZoneName: 'short',
  }).format(d)
}

/** Readable text colour on top of a team colour (WCAG relative luminance). */
export function textOn(hex: string): '#15171B' | '#E7E9EC' {
  const n = parseInt(hex, 16)
  const channel = (v: number) => {
    const s = v / 255
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4
  }
  const lum =
    0.2126 * channel((n >> 16) & 255) + 0.7152 * channel((n >> 8) & 255) + 0.0722 * channel(n & 255)
  return lum > 0.35 ? '#15171B' : '#E7E9EC'
}

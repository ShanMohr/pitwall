import { describe, expect, it } from 'vitest'
import {
  MISSING,
  formatDuration,
  formatGap,
  formatPoints,
  formatRaceTime,
  gapsToFastest,
  textOn,
} from './format'

describe('formatDuration', () => {
  it.each([
    [89_179, '1:29.179'],
    [5_504_742, '1:31:44.742'],
    [59_999, '59.999'],
    [60_000, '1:00.000'],
    [3_600_000, '1:00:00.000'],
    [7, '0.007'],
  ])('%i ms → %s', (ms, expected) => {
    expect(formatDuration(ms)).toBe(expected)
  })

  it('renders missing values as a dash, never zero', () => {
    expect(formatDuration(null)).toBe(MISSING)
    expect(formatDuration(undefined)).toBe(MISSING)
    expect(formatDuration(Number.NaN)).toBe(MISSING)
  })
})

describe('formatGap', () => {
  it('signs gaps', () => {
    expect(formatGap(123)).toBe('+0.123')
    expect(formatGap(61_234)).toBe('+1:01.234')
    expect(formatGap(-250)).toBe('−0.250')
    expect(formatGap(0)).toBe('0.000')
    expect(formatGap(null)).toBe(MISSING)
  })
})

describe('gapsToFastest', () => {
  it('measures from the fastest valid time and keeps missing as null', () => {
    expect(gapsToFastest([91_500, 91_234, null, 92_000])).toEqual([266, 0, null, 766])
  })
  it('returns all null when nobody set a time', () => {
    expect(gapsToFastest([null, null])).toEqual([null, null])
  })
})

describe('formatRaceTime', () => {
  it('shows total time for the winner and gaps for others', () => {
    expect(formatRaceTime(5_504_742, 1)).toBe('1:31:44.742')
    expect(formatRaceTime(22_457, 2)).toBe('+22.457')
    expect(formatRaceTime(null, 15)).toBe(MISSING)
  })
})

describe('formatPoints', () => {
  it('keeps half points', () => {
    expect(formatPoints(25)).toBe('25')
    expect(formatPoints(12.5)).toBe('12.5')
    expect(formatPoints(null)).toBe(MISSING)
  })
})

describe('textOn', () => {
  it('picks readable text for light and dark team colours', () => {
    expect(textOn('FFB020')).toBe('#15171B')
    expect(textOn('1E1E64')).toBe('#E7E9EC')
  })
})

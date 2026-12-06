import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { useConnection } from '../state/connection'
import { API_BASE, ApiError, demoUrl, getJson } from './client'

const json = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })

describe('getJson', () => {
  const fetchMock = vi.fn<typeof fetch>()
  beforeEach(() => {
    vi.stubGlobal('fetch', fetchMock)
    fetchMock.mockReset()
  })
  afterEach(() => vi.unstubAllGlobals())

  it('reads the API in live mode', async () => {
    useConnection.setState({ mode: 'live' })
    fetchMock.mockResolvedValue(json(200, { data: [1], meta: { synthetic: false } }))
    const body = await getJson<number[]>('/api/v1/seasons')
    expect(body.data).toEqual([1])
    expect(String(fetchMock.mock.calls[0]?.[0])).toBe(`${API_BASE}/api/v1/seasons`)
  })

  it('reads bundled synthetic files in demo mode', async () => {
    useConnection.setState({ mode: 'demo' })
    fetchMock.mockResolvedValue(json(200, { data: [], meta: { synthetic: true } }))
    await getJson('/api/v1/seasons')
    expect(String(fetchMock.mock.calls[0]?.[0])).toBe(demoUrl('/api/v1/seasons'))
    expect(demoUrl('/api/v1/seasons')).toMatch(/demo\/api\/v1\/seasons\.json$/)
  })

  it('maps API error bodies to ApiError with the stable code', async () => {
    useConnection.setState({ mode: 'live' })
    fetchMock.mockResolvedValue(json(409, { error: { code: 'SESSION_NOT_STARTED', message: 'Not yet.' } }))
    await expect(getJson('/x')).rejects.toMatchObject({ code: 'SESSION_NOT_STARTED', status: 409 })
  })

  it('marks the server unreachable on network failure', async () => {
    useConnection.setState({ mode: 'live', wakingSince: null })
    fetchMock.mockRejectedValue(new TypeError('Failed to fetch'))
    await expect(getJson('/x')).rejects.toBeInstanceOf(ApiError)
    expect(useConnection.getState().mode).toBe('waking')
  })

  it('explains views missing from the demo', async () => {
    useConnection.setState({ mode: 'demo' })
    fetchMock.mockResolvedValue(new Response('', { status: 404 }))
    await expect(getJson('/x')).rejects.toMatchObject({ code: 'DEMO_NOT_AVAILABLE' })
  })
})

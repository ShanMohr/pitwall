import { act, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it } from 'vitest'
import { useConnection } from '../state/connection'
import { ConnectionBanner, DataBadge } from './DataSource'

const reset = (mode: ReturnType<typeof useConnection.getState>['mode']) =>
  act(() => useConnection.setState({ mode, wakingSince: mode === 'waking' ? Date.now() : null, demoReason: null, restoredAt: null }))

describe('data-source labelling', () => {
  beforeEach(() => reset('probing'))

  it('labels live data as real', () => {
    reset('live')
    render(<DataBadge />)
    expect(screen.getByRole('status')).toHaveTextContent('Real data')
  })

  it('labels demo mode as synthetic in words, with a banner', () => {
    reset('demo')
    render(
      <>
        <ConnectionBanner />
        <DataBadge />
      </>,
    )
    expect(screen.getByRole('alert')).toHaveTextContent('It is not real Formula 1 data')
    expect(screen.getByRole('status')).toHaveTextContent('Synthetic demo')
  })

  it('trusts the payload: a live server in synthetic mode is labelled synthetic', () => {
    reset('live')
    render(
      <>
        <ConnectionBanner syntheticPayload />
        <DataBadge syntheticPayload />
      </>,
    )
    expect(screen.getByRole('alert')).toHaveTextContent('synthetic mode')
    expect(screen.getByRole('status')).toHaveTextContent('Synthetic demo')
    expect(screen.queryByText('Real data')).not.toBeInTheDocument()
  })

  it('offers the demo while the server wakes, and switches on request', async () => {
    reset('waking')
    render(<ConnectionBanner />)
    await userEvent.click(screen.getByRole('button', { name: 'Explore the synthetic demo now' }))
    expect(useConnection.getState().mode).toBe('demo')
    expect(useConnection.getState().demoReason).toBe('chosen')
  })

  it('announces when real data returns after the demo', () => {
    reset('demo')
    act(() => useConnection.getState().setLive())
    render(<ConnectionBanner />)
    expect(screen.getByRole('status')).toHaveTextContent("You're now viewing real data")
  })
})

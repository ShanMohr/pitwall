import type { Season } from '../api/types'
import { usePreferences } from '../state/preferences'
import { DataBadge } from './DataSource'
import { Logo } from './Logo'

interface Props {
  seasons: Season[] | undefined
  season: number | null
  onSeason: (year: number) => void
  syntheticPayload: boolean
}

export function Header({ seasons, season, onSeason, syntheticPayload }: Props) {
  const { experience, setExperience } = usePreferences()
  return (
    <header className="sticky top-0 z-20 border-b border-rail bg-graphite/95 backdrop-blur">
      <div className="mx-auto flex max-w-[1600px] flex-wrap items-center gap-x-6 gap-y-3 px-4 py-3 sm:px-6">
        <Logo />
        <label className="flex items-center gap-2 text-sm text-steel">
          Season
          <select
            className="num rounded-sm border border-rail bg-carbon px-2 py-1 text-sm text-bone disabled:opacity-50"
            value={season ?? ''}
            disabled={!seasons}
            onChange={(e) => onSeason(Number(e.target.value))}
          >
            {!seasons && <option>…</option>}
            {seasons?.map((s) => (
              <option key={s.year} value={s.year}>
                {s.year}
              </option>
            ))}
          </select>
        </label>
        <div className="ml-auto flex items-center gap-3">
          <fieldset className="flex rounded-sm border border-rail p-0.5" aria-label="Explanation level">
            {(['beginner', 'advanced'] as const).map((level) => (
              <label
                key={level}
                className={`cursor-pointer rounded-[2px] px-3 py-1 text-sm font-semibold capitalize has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-signal ${
                  experience === level ? 'bg-carbon-hi text-bone' : 'text-steel hover:text-bone'
                }`}
              >
                <input
                  type="radio"
                  name="experience"
                  value={level}
                  checked={experience === level}
                  onChange={() => setExperience(level)}
                  className="sr-only"
                />
                {level === 'beginner' ? 'Explain' : 'Advanced'}
              </label>
            ))}
          </fieldset>
          <DataBadge syntheticPayload={syntheticPayload} />
        </div>
      </div>
    </header>
  )
}

import type { Meta } from '../api/types'

export function Footer({ meta }: { meta: Meta | undefined }) {
  return (
    <footer className="mt-16 border-t border-rail">
      <div className="mx-auto max-w-[1600px] space-y-2 px-4 py-6 text-xs text-steel sm:px-6">
        {meta && <p className={meta.synthetic ? 'font-semibold text-synthetic' : ''}>{meta.attribution}</p>}
        <p className="max-w-[90ch]">
          PITWALL is an independent, unofficial project and is not affiliated with Formula 1, the FIA or any racing
          team. F1, FORMULA ONE, FORMULA 1 and related marks are trade marks of Formula One Licensing B.V.
        </p>
        <p>
          <a className="text-bone underline-offset-2 hover:underline" href="https://github.com/ShanMohr/pitwall">
            Source code and documentation on GitHub
          </a>
          <span className="mx-2" aria-hidden="true">/</span>
          MIT licence
        </p>
      </div>
    </footer>
  )
}

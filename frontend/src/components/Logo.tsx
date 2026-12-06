/** Circuit-drawn "P": main straight (stem), hairpin (bowl), car on track (dot). */
export function Mark({ size = 32 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true">
      <path
        d="M9 26.5V9.5A3.5 3.5 0 0 1 12.5 6H17a6 6 0 0 1 0 12h-1.5"
        fill="none"
        stroke="var(--color-signal)"
        strokeWidth="3.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="15.5" cy="18" r="2.4" fill="var(--color-bone)" />
    </svg>
  )
}

export function Logo() {
  return (
    <a href={import.meta.env.BASE_URL} className="flex items-center gap-2.5 rounded-sm" aria-label="PITWALL home">
      <Mark />
      <span className="flex flex-col leading-none">
        <span className="text-xl font-bold tracking-[0.06em]">PITWALL</span>
        <span className="text-xs font-medium text-steel">F1 Telemetry Lab</span>
      </span>
    </a>
  )
}

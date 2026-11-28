export function Logo() {
  return (
    <div className="inline-flex items-center gap-3">
      <svg
        viewBox="0 0 44 44"
        className="h-10 w-10 text-forest"
        fill="none"
        aria-hidden="true"
      >
        <path
          d="M4 32V23A18 18 0 0 1 40 23V32
             M13 32V23A9 9 0 0 1 31 23V32
             M4 32H40"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
        />
      </svg>

      <div>
        <span className="font-display text-2xl tracking-tight text-ink">
          coursebridge.
        </span>

        <span className="block text-[9px] tracking-[0.22em] text-muted uppercase">
          Curriculum intelligence
        </span>
      </div>
    </div>
  )
}

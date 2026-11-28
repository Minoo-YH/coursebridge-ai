export function HeroArtwork() {
  return (
    <figure className="mx-auto w-full max-w-md">
      <svg
        viewBox="0 0 340 310"
        className="w-full text-forest"
        role="img"
        aria-labelledby="artwork-title"
      >
        <title id="artwork-title">
          Connected learning outcomes, workload and assessment
        </title>

        <g
          fill="none"
          stroke="currentColor"
          strokeWidth="0.8"
          opacity="0.48"
        >
          {Array.from({ length: 16 }, (_, index) => (
            <ellipse
              key={index}
              cx="170"
              cy="145"
              rx="67"
              ry="112"
              transform={`rotate(${index * 11.25} 170 145)`}
            />
          ))}

          <circle
            cx="170"
            cy="145"
            r="126"
            strokeDasharray="2 6"
          />
        </g>

        <circle
          cx="170"
          cy="145"
          r="27"
          fill="var(--color-paper)"
          stroke="currentColor"
        />

        <g fill="currentColor">
          <circle cx="170" cy="145" r="5" />
          <circle cx="170" cy="19" r="4" />
          <circle cx="61" cy="208" r="4" />
          <circle cx="279" cy="208" r="4" />
        </g>

        <g
          fill="var(--color-muted)"
          fontSize="9"
          letterSpacing="1.5"
          textAnchor="middle"
        >
          <text x="170" y="10">OUTCOMES</text>
          <text x="52" y="231">WORKLOAD</text>
          <text x="283" y="231">ASSESSMENT</text>
        </g>
      </svg>

      <figcaption className="text-center text-[10px] uppercase tracking-[0.2em] text-muted">
        Fig. 01 — Connected learning
      </figcaption>
    </figure>
  )
}
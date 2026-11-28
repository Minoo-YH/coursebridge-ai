import { ArrowUpRight, Clock3, Layers, BookOpen } from 'lucide-react'
import { HeroArtwork } from '../components/brand/HeroArtwork'

interface HomePageProps {
  onStartAudit: () => void
}

const features = [
  {
    number: '01',
    title: 'Workload balance',
    description: 'Compare planned learning hours with ECTS expectations.',
    icon: Clock3,
  },
  {
    number: '02',
    title: 'Learning alignment',
    description: 'Explore connections between learning outcomes and course materials.',
    icon: Layers,
  },
  {
    number: '03',
    title: 'Assessment clarity',
    description: 'Identify ambiguity in exam instructions and grading criteria.',
    icon: BookOpen,
  },
]

export function HomePage({ onStartAudit }: HomePageProps) {
  return (
    <>
      <section className="grid items-center gap-12 py-12 lg:grid-cols-[1.4fr_1fr] lg:py-20">
        <div>
          <p className="mb-8 text-xs font-medium uppercase tracking-[0.25em] text-forest">
            Curriculum intelligence / 01
          </p>

          <h1 className="font-display text-5xl leading-[1.1] tracking-tight xl:text-7xl">
            Clarity in learning.
            <span className="block italic text-forest">
              Confidence in teaching.
            </span>
          </h1>

          <p className="mt-8 max-w-lg leading-relaxed text-muted">
            Connect learning outcomes, course workload and
            assessment through evidence-based AI analysis.
          </p>

          <button
            type="button"
            onClick={onStartAudit}
            className="mt-9 inline-flex items-center gap-8 bg-forest px-6 py-4 text-sm font-medium text-white transition-colors hover:bg-ink"
          >
            Start a course audit
            <ArrowUpRight size={18} aria-hidden="true" />
          </button>

          <p className="mt-4 text-xs text-muted">
            AI-assisted analysis · Human-led decisions
          </p>
        </div>

        <HeroArtwork />
      </section>

      <section
        aria-label="Analysis capabilities"
        className="grid border-y border-stone md:grid-cols-3"
      >
        {features.map(({ number, title, description, icon: Icon }) => (
          <article
            key={number}
            className="border-b border-stone px-6 py-9 last:border-b-0 md:border-r md:border-b-0 md:last:border-r-0"
          >
            <div className="mb-7 flex items-center justify-between">
              <Icon
                size={25}
                strokeWidth={1.4}
                className="text-forest"
                aria-hidden="true"
              />
              <span className="text-xs tracking-widest text-muted">
                / {number}
              </span>
            </div>

            <h2 className="font-display text-2xl">{title}</h2>

            <p className="mt-3 text-sm leading-relaxed text-muted">
              {description}
            </p>
          </article>
        ))}
      </section>

      <section className="flex flex-wrap justify-between gap-4 py-8 text-xs text-muted">
        <span>Built for higher education.</span>
        <span>Evidence-grounded · ECTS-aware · Teacher-reviewed</span>
      </section>
    </>
  )
}

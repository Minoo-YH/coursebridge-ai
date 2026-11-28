import { ArrowLeft } from 'lucide-react'
import { AuditWizard } from '../components/audit/AuditWizard'

interface AuditPageProps {
  onBack: () => void
}

export function AuditPage({ onBack }: AuditPageProps) {
  return (
    <section className="mx-auto max-w-4xl py-8">
      <button
        type="button"
        onClick={onBack}
        className="mb-10 inline-flex items-center gap-2 text-sm text-forest"
      >
        <ArrowLeft size={16} aria-hidden="true" />
        Back to overview
      </button>

      <p className="mb-4 text-xs uppercase tracking-[0.2em] text-forest">
        Course analysis / 02
      </p>

      <h1 className="font-display text-5xl tracking-tight sm:text-6xl">
        Every course tells a story.
      </h1>

      <p className="mt-4 font-display text-2xl italic text-forest">
        Let's understand yours.
      </p>

      <AuditWizard
        onSubmit={() => {
          window.alert('Course information is ready for analysis.')
        }}
      />
    </section>
  )
}
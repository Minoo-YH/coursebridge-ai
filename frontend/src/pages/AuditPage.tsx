import { ArrowLeft } from 'lucide-react'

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

      <h1 className="font-display text-5xl tracking-tight">
        New course audit.
      </h1>

      <p className="mt-4 text-muted">
        Provide course information and supporting evidence
        to begin your curriculum analysis.
      </p>

      <div className="mt-10 border border-stone bg-surface p-8">
        <h2 className="font-display text-2xl">
          Course information
        </h2>

        <p className="mt-3 text-sm text-muted">
          Course input form — under development.
        </p>
      </div>
    </section>
  )
}

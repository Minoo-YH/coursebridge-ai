import { useState } from 'react'
import { ArrowLeft, LoaderCircle } from 'lucide-react'
import { AuditWizard } from '../components/audit/AuditWizard'
import { AuditResults } from '../components/audit/AuditResults'
import { runAudit } from '../services/auditApi'
import type {
  AuditRequest,
  AuditResponse,
} from '../types/audit'

export function AuditPage({
  onBack,
}: {
  onBack: () => void
}) {
  const [result, setResult] =
    useState<AuditResponse | null>(null)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleAudit(payload: AuditRequest) {
    if (loading) return

    setLoading(true)
    setError('')

    try {
      const response = await runAudit(payload)
      setResult(response)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Analysis failed. Please try again.',
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="mx-auto max-w-4xl py-8">
      <button
        type="button"
        disabled={loading}
        onClick={onBack}
        className="mb-10 inline-flex items-center gap-2 text-sm text-forest disabled:opacity-50"
      >
        <ArrowLeft size={16} aria-hidden="true" />
        Back to overview
      </button>

      {!result && (
        <>
          <p className="mb-4 text-xs uppercase tracking-[0.2em] text-forest">
            Course analysis / 02
          </p>

          <h1 className="font-display text-5xl tracking-tight sm:text-6xl">
            Every course tells a story.
          </h1>

          <p className="mt-4 font-display text-2xl italic text-forest">
            Let's understand yours.
          </p>
        </>
      )}

      {error && (
        <div
          role="alert"
          className="mt-8 border-l-2 border-danger bg-surface p-5 text-sm text-danger"
        >
          {error}
        </div>
      )}

      <fieldset
        disabled={loading}
        hidden={result !== null || loading}
        className="m-0 min-w-0 border-0 p-0"
      >
        <AuditWizard onSubmit={handleAudit} />
      </fieldset>

      {loading && (
        <div
          role="status"
          className="flex flex-col items-center py-24 text-center"
        >
          <LoaderCircle
            size={40}
            strokeWidth={1}
            className="animate-spin text-forest"
            aria-hidden="true"
          />

          <h2 className="mt-8 font-display text-3xl">
            Connecting the evidence.
          </h2>

          <p className="mt-4 max-w-md text-sm leading-relaxed text-muted">
            Analysing learning outcomes, workload
            and assessment transparency.
          </p>
        </div>
      )}

      {result && (
        <AuditResults
          result={result}
          onBack={() => setResult(null)}
        />
      )}
    </section>
  )
}
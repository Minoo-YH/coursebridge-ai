import { ArrowLeft, FileText } from 'lucide-react'
import type { AuditResponse } from '../../types/audit'

interface AuditResultsProps {
  result: AuditResponse
  onBack: () => void
}

const sourceLabels = {
  outcomes: 'Learning outcomes',
  materials: 'Course materials',
  exam: 'Assessment instructions',
}

export function AuditResults({
  result,
  onBack,
}: AuditResultsProps) {
  const deviation =
    (result.difference / result.budget) * 100

  const maximum = Math.max(
    result.budget,
    result.total,
    1,
  )

  return (
    <section className="mt-12 space-y-10">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <p className="text-xs uppercase tracking-[0.2em] text-forest">
          Analysis report / 03
        </p>

        <span className="border border-stone px-3 py-2 text-xs text-muted">
          {result.mode === 'live-ai'
            ? 'Live AI analysis'
            : 'Workload analysis only'}
        </span>
      </div>

      <h2 className="font-display text-5xl tracking-tight">
        A clearer perspective.
      </h2>

      <section className="border-y border-stone py-8">
        <p className="mb-6 text-xs uppercase tracking-widest text-muted">
          01 / Workload balance
        </p>

        <div className="grid grid-cols-2 gap-6 sm:grid-cols-3">
          {[
            ['Expected', `${result.budget}h`],
            ['Planned', `${result.total}h`],
            [
              'Difference',
              `${result.difference > 0 ? '+' : ''}${result.difference}h`,
            ],
          ].map(([label, value]) => (
            <div key={label}>
              <p className="text-sm text-muted">{label}</p>
              <p className="mt-2 font-display text-4xl text-forest">
                {value}
              </p>
            </div>
          ))}
        </div>

        <div className="mt-10 space-y-5">
          {[
            {
              label: 'Expected workload',
              value: result.budget,
              color: 'bg-sage',
            },
            {
              label: 'Planned workload',
              value: result.total,
              color: 'bg-forest',
            },
          ].map(item => (
            <div key={item.label}>
              <div className="mb-2 flex justify-between text-sm">
                <span>{item.label}</span>
                <span>{item.value}h</span>
              </div>

              <div className="h-4 bg-stone/40">
                <div
                  className={`h-full ${item.color}`}
                  style={{
                    width: `${item.value / maximum * 100}%`,
                  }}
                />
              </div>
            </div>
          ))}
        </div>

        <p className="mt-6 text-sm text-muted">
          Workload deviation: {deviation.toFixed(2)}%
        </p>
      </section>

      <section>
        <div className="mb-6 flex items-center justify-between">
          <h2 className="font-display text-3xl">
            Evidence & findings.
          </h2>

          <span className="text-sm text-muted">
            {result.findings.length} findings
          </span>
        </div>

        {result.findings.length === 0 && (
          <div className="border border-stone p-6 text-sm text-muted">
            {result.mode === 'live-ai'
              ? 'No evidence-verified findings were returned.'
              : 'AI document analysis is unavailable.'}
          </div>
        )}

        <div className="space-y-5">
          {result.findings.map((finding, index) => (
            <article
              key={index}
              className="border border-stone bg-surface p-6 sm:p-8"
            >
              <div className="flex items-center justify-between gap-4">
                <span className="text-xs uppercase tracking-widest text-forest">
                  {finding.category}
                </span>

                <span className="text-xs text-muted">
                  / {String(index + 1).padStart(2, '0')}
                </span>
              </div>

              <h3 className="mt-5 font-display text-2xl leading-snug">
                {finding.summary}
              </h3>

              <blockquote className="mt-6 border-l-2 border-forest bg-paper p-5">
                <div className="mb-3 flex items-center gap-2 text-xs text-muted">
                  <FileText size={14} aria-hidden="true" />
                  {sourceLabels[finding.source]}
                </div>

                <p className="font-display text-lg italic">
                  “{finding.quote}”
                </p>
              </blockquote>

              <p className="mt-6 text-xs font-medium uppercase tracking-widest text-forest">
                Recommended action
              </p>

              <p className="mt-3 text-sm leading-relaxed text-muted">
                {finding.action}
              </p>
            </article>
          ))}
        </div>
      </section>

      <div className="border-l-2 border-forest bg-sage p-6 text-sm leading-relaxed">
        {result.notice}
      </div>

      {result.persistence_status === 'saved' && (
        <p className="text-sm text-success">
          Audit saved successfully.
        </p>
      )}

      {result.persistence_status === 'failed' && (
        <p className="text-sm text-warning">
          {result.persistence_notice}
        </p>
      )}

      <button
        type="button"
        onClick={onBack}
        className="inline-flex items-center gap-2 text-sm text-forest"
      >
        <ArrowLeft size={16} aria-hidden="true" />
        Back to course information
      </button>
    </section>
  )
}
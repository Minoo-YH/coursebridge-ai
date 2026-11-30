import { useEffect, useState } from 'react'
import { ArrowLeft, ArrowUpRight, LoaderCircle } from 'lucide-react'
import { getAuditHistory } from '../services/historyApi'
import { AuditResults } from '../components/audit/AuditResults'
import type { AuditRecord } from '../types/history'

export function HistoryPage({
  onBack,
}: {
  onBack: () => void
}) {
  const [records, setRecords] = useState<AuditRecord[]>([])
  const [selected, setSelected] = useState<AuditRecord | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    getAuditHistory()
      .then(data => {
        if (active) setRecords(data.audits)
      })
      .catch(err => {
        if (active) setError(err.message)
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [])

  const stats = [
    {
      label: 'Recent audits',
      value: records.length,
    },
    {
      label: 'AI analyses',
      value: records.filter(r => r.mode === 'live-ai').length,
    },
    {
      label: 'Overloaded',
      value: records.filter(
        r => r.workload.status === 'overloaded',
      ).length,
    },
  ]

  return (
    <section className="mx-auto max-w-4xl py-8">
      <button
        type="button"
        onClick={onBack}
        className="mb-10 inline-flex items-center gap-2 text-sm text-forest"
      >
        <ArrowLeft size={16} />
        Back to overview
      </button>

      {selected ? (
        <AuditResults
          result={{
            budget: selected.workload.expected_hours,
            total: selected.workload.actual_hours,
            difference: selected.workload.difference_hours,
            mode: selected.mode,
            findings: selected.findings,
            notice: 'Archived analysis. AI findings require teacher review.',
            audit_id: selected.audit_id,
            created_at: selected.created_at,
            persistence_status: 'saved',
          }}
          onBack={() => setSelected(null)}
        />
      ) : (
        <>
          <p className="mb-4 text-xs uppercase tracking-[0.2em] text-forest">
            Course archive / 04
          </p>

          <h1 className="font-display text-5xl tracking-tight sm:text-6xl">
            A record of progress.
          </h1>

          <p className="mt-5 text-sm leading-relaxed text-muted">
            Revisit previous analyses and explore curriculum findings.
          </p>

          {loading && (
            <div role="status" className="flex justify-center py-20">
              <LoaderCircle
                className="animate-spin text-forest"
                size={32}
              />
            </div>
          )}

          {error && (
            <p role="alert" className="mt-10 border-l-2 border-danger p-5 text-danger">
              {error}
            </p>
          )}

          {!loading && !error && (
            <>
              <div className="my-12 grid grid-cols-3 gap-4 border-y border-stone py-8">
                {stats.map(stat => (
                  <div key={stat.label}>
                    <p className="text-sm text-muted">
                      {stat.label}
                    </p>
                    <p className="mt-3 font-display text-4xl text-forest">
                      {String(stat.value).padStart(2, '0')}
                    </p>
                  </div>
                ))}
              </div>

              {records.length === 0 && (
                <p className="py-10 text-muted">
                  No saved audits yet.
                </p>
              )}

              {records.map(record => (
                <button
                  type="button"
                  key={record.audit_id}
                  onClick={() => setSelected(record)}
                  className="flex w-full items-center justify-between gap-5 border-b border-stone px-2 py-7 text-left transition-colors hover:bg-sage/30"
                >
                  <div>
                    <h2 className="font-display text-2xl">
                      {record.course?.course_name || 'Untitled course'}
                    </h2>

                    <p className="mt-2 text-xs text-muted">
                      {record.course?.course_code || 'No course code'}
                      {' · '}
                      {record.ects} ECTS
                      {' · '}
                      {new Date(record.created_at).toLocaleDateString('en-GB')}
                    </p>

                    <p className={`mt-3 text-xs capitalize ${
                      record.workload.status === 'balanced'
                        ? 'text-success'
                        : 'text-warning'
                    }`}>
                      {record.workload.status}
                    </p>
                  </div>

                  <div className="flex items-center gap-5">
                    <span className="font-display text-2xl text-forest">
                      {record.workload.difference_hours > 0 ? '+' : ''}
                      {record.workload.difference_hours}h
                    </span>
                    <ArrowUpRight size={20} className="text-forest" />
                  </div>
                </button>
              ))}
            </>
          )}
        </>
      )}
    </section>
  )
}

import type {
  AuditRequest,
  AuditResponse,
} from '../types/audit'

export async function runAudit(
  payload: AuditRequest,
): Promise<AuditResponse> {
  const response = await fetch('/api/audit', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
    signal: AbortSignal.timeout(120_000),
  })

  const data = await response.json()

  // Preserve deterministic workload results
  // when the AI provider is unavailable.
  if (
    response.status === 502 &&
    data.mode === 'calculation-only'
  ) {
    return data as AuditResponse
  }

  if (!response.ok) {
    throw new Error(
      data.error || 'Unable to complete the course audit.',
    )
  }

  return data as AuditResponse
}
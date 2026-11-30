import type {
  AuditHistoryResponse,
  AuditRecord,
} from '../types/history'

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(path, {
    signal: AbortSignal.timeout(15_000),
    headers: {
      Accept: 'application/json',
    },
  })

  if (!response.ok) {
    if (response.status === 404) {
      throw new Error(
        'Audit history is disabled or the record was not found.',
      )
    }

    throw new Error('Unable to retrieve audit history.')
  }

  return response.json() as Promise<T>
}

export function getAuditHistory(
  limit = 20,
): Promise<AuditHistoryResponse> {
  return getJson<AuditHistoryResponse>(
    `/api/audits?limit=${limit}`,
  )
}

export function getAuditById(
  auditId: string,
): Promise<AuditRecord> {
  return getJson<AuditRecord>(
    `/api/audits/${encodeURIComponent(auditId)}`,
  )
}

import type {
  AuditFinding,
  CourseMetadata,
} from './audit'

export type WorkloadStatus =
  | 'balanced'
  | 'overloaded'
  | 'underloaded'

export interface WorkloadSnapshot {
  expected_hours: number
  actual_hours: number
  difference_hours: number
  deviation_percentage: number
  status: WorkloadStatus
}

export interface AuditRecord {
  audit_id: string
  created_at: string
  course: CourseMetadata | null
  ects: number
  workload: WorkloadSnapshot
  findings: AuditFinding[]
  mode: 'live-ai' | 'calculation-only'
  schema_version: 1
}

export interface AuditHistoryResponse {
  audits: AuditRecord[]
  count: number
}

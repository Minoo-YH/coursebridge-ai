export type GradingScale = '0-5' | 'pass-fail' | 'unspecified'

export interface CourseMetadata {
  course_name: string
  course_code: string | null
  academic_year: string | null
  grading_scale: GradingScale
}

export interface CourseSources {
  outcomes: string
  materials: string
  exam: string
}

export interface AuditRequest {
  course: CourseMetadata
  ects: number
  hours: [number, number, number, number]
  sources: CourseSources
}

export interface AuditFinding {
  category: string
  summary: string
  source: keyof CourseSources
  quote: string
  action: string
}

export interface AuditResponse {
  budget: number
  total: number
  difference: number
  mode: 'live-ai' | 'calculation-only'
  findings: AuditFinding[]
  notice: string
  audit_id?: string | null
  created_at?: string | null
  persistence_status?: 'saved' | 'disabled' | 'failed'
  persistence_notice?: string
}

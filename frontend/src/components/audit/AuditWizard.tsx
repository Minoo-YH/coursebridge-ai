import { useState } from 'react'
import type { FormEvent } from 'react'
import { ArrowLeft, ArrowRight, Check } from 'lucide-react'
import { FormField, fieldClass } from './FormField'
import type {
  AuditRequest,
  CourseMetadata,
  CourseSources,
  GradingScale,
} from '../../types/audit'

const steps = ['Course', 'Workload', 'Evidence', 'Review']

const workloadLabels = [
  'Lectures and contact teaching',
  'Assignments and projects',
  'Independent study',
  'Exam preparation and assessment',
]

const initialCourse: CourseMetadata = {
  course_name: '',
  course_code: null,
  academic_year: null,
  grading_scale: 'unspecified',
}

const initialSources: CourseSources = {
  outcomes: '',
  materials: '',
  exam: '',
}

interface AuditWizardProps {
  onSubmit: (data: AuditRequest) => void
}

export function AuditWizard({ onSubmit }: AuditWizardProps) {
  const [step, setStep] = useState(0)
  const [course, setCourse] = useState(initialCourse)
  const [ects, setEcts] = useState('5')
  const [hours, setHours] = useState(['0', '0', '0', '0'])
  const [sources, setSources] = useState(initialSources)

  const expected = Number(ects) * 27
  const total = hours.reduce((sum, value) => sum + Number(value), 0)

  function updateCourse<K extends keyof CourseMetadata>(
    key: K,
    value: CourseMetadata[K],
  ) {
    setCourse(previous => ({ ...previous, [key]: value }))
  }

  function updateSource(key: keyof CourseSources, value: string) {
    setSources(previous => ({ ...previous, [key]: value }))
  }

  function updateHours(index: number, value: string) {
    setHours(previous =>
      previous.map((hour, i) => i === index ? value : hour),
    )
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (step < 3) {
      setStep(previous => previous + 1)
      return
    }

    onSubmit({
      course: {
        ...course,
        course_name: course.course_name.trim(),
        course_code: course.course_code?.trim() || null,
        academic_year: course.academic_year || null,
      },
      ects: Number(ects),
      hours: [
        Number(hours[0]),
        Number(hours[1]),
        Number(hours[2]),
        Number(hours[3]),
      ],
      sources,
    })
  }

  return (
    <div className="mt-12">
      <ol className="mb-10 grid grid-cols-4 gap-3">
        {steps.map((label, index) => (
          <li
            key={label}
            aria-current={index === step ? 'step' : undefined}
            className="space-y-3"
          >
            <div
              className={`h-0.5 ${
                index <= step ? 'bg-forest' : 'bg-stone'
              }`}
            />

            <div className="flex items-center gap-2 text-xs">
              {index < step ? (
                <Check size={13} className="text-forest" />
              ) : (
                <span className="text-muted">0{index + 1}</span>
              )}

              <span className={index === step
                ? 'font-medium text-forest'
                : 'text-muted'}>
                {label}
              </span>
            </div>
          </li>
        ))}
      </ol>

      <form
        onSubmit={handleSubmit}
        className="border border-stone bg-surface p-6 sm:p-10"
      >
        {step === 0 && (
          <section className="space-y-6">
            <h2 className="font-display text-3xl">
              Academic context.
            </h2>

            <p className="text-sm text-muted">
              Tell us about the course you want to analyse.
            </p>

            <FormField label="Course name">
              <input
                className={fieldClass}
                required
                pattern=".*\S.*"
                maxLength={200}
                value={course.course_name}
                placeholder="Python Programming"
                onChange={e => updateCourse('course_name', e.target.value)}
              />
            </FormField>

            <div className="grid gap-6 sm:grid-cols-2">
              <FormField label="Course code (optional)">
                <input
                  className={fieldClass}
                  maxLength={50}
                  value={course.course_code ?? ''}
                  placeholder="ICT101"
                  onChange={e => updateCourse('course_code', e.target.value)}
                />
              </FormField>

              <FormField
                label="Academic year (optional)"
                hint="Format: YYYY-YYYY"
              >
                <input
                  className={fieldClass}
                  pattern="[0-9]{4}-[0-9]{4}"
                  value={course.academic_year ?? ''}
                  placeholder="2026-2027"
                  onChange={e => updateCourse('academic_year', e.target.value)}
                />
              </FormField>
            </div>

            <FormField label="Grading scale">
              <select
                className={fieldClass}
                value={course.grading_scale}
                onChange={e => updateCourse(
                  'grading_scale',
                  e.target.value as GradingScale,
                )}
              >
                <option value="unspecified">Not specified</option>
                <option value="0-5">Numerical grading (0–5)</option>
                <option value="pass-fail">Pass / Fail</option>
              </select>
            </FormField>
          </section>
        )}

        {step === 1 && (
          <section className="space-y-6">
            <h2 className="font-display text-3xl">
              Time to learn.
            </h2>

            <p className="text-sm text-muted">
              Understand how learning hours relate to course credits.
            </p>

            <FormField label="Course credits (ECTS)">
              <input
                className={fieldClass}
                type="number"
                required
                min="0.1"
                max="60"
                step="0.1"
                value={ects}
                onChange={e => setEcts(e.target.value)}
              />
            </FormField>

            <div className="grid gap-6 sm:grid-cols-2">
              {workloadLabels.map((label, index) => (
                <FormField key={label} label={label}>
                  <input
                    className={fieldClass}
                    type="number"
                    required
                    min="0"
                    max="2000"
                    step="0.1"
                    value={hours[index]}
                    onChange={e => updateHours(index, e.target.value)}
                  />
                </FormField>
              ))}
            </div>

            <div className="grid grid-cols-2 gap-6 border-y border-stone bg-paper p-6">
              <div>
                <p className="text-xs text-muted">Expected hours</p>
                <p className="mt-2 font-display text-4xl text-forest">
                  {expected.toFixed(1)}h
                </p>
              </div>

              <div>
                <p className="text-xs text-muted">Planned hours</p>
                <p className="mt-2 font-display text-4xl">
                  {total.toFixed(1)}h
                </p>
              </div>
            </div>

            <p className="text-xs text-muted">
              Calculation reference: 27 learning hours per ECTS.
            </p>
          </section>
        )}

        {step === 2 && (
          <section className="space-y-6">
            <h2 className="font-display text-3xl">
              Learning through evidence.
            </h2>

            <p className="text-sm leading-relaxed text-muted">
              Provide authorised course documents or synthetic examples.
              Do not include personal or confidential student information.
            </p>

            {([
              ['outcomes', 'Learning outcomes'],
              ['materials', 'Course materials and weekly topics'],
              ['exam', 'Exam instructions and grading criteria'],
            ] as const).map(([key, label]) => (
              <FormField
                key={key}
                label={label}
                hint={`${sources[key].length} / 12,000 characters`}
              >
                <textarea
                  className={`${fieldClass} min-h-36 resize-y`}
                  required
                  maxLength={12000}
                  value={sources[key]}
                  onChange={e => {
                    updateSource(key, e.target.value)
                    e.target.setCustomValidity(
                      e.target.value.trim()
                        ? ''
                        : 'Please enter course evidence.',
                    )
                  }}
                />
              </FormField>
            ))}
          </section>
        )}

        {step === 3 && (
          <section className="space-y-6">
            <h2 className="font-display text-3xl">
              Ready for a clearer perspective?
            </h2>

            <div className="divide-y divide-stone border-y border-stone">
              {[
                ['Course', course.course_name],
                ['Course code', course.course_code || 'Not specified'],
                ['Academic year', course.academic_year || 'Not specified'],
                ['Grading scale', course.grading_scale],
                ['Credits', `${ects} ECTS`],
                ['Expected workload', `${expected.toFixed(1)} hours`],
                ['Planned workload', `${total.toFixed(1)} hours`],
                ['Evidence', '3 course documents'],
              ].map(([label, value]) => (
                <div
                  key={label}
                  className="flex flex-wrap justify-between gap-3 py-4 text-sm"
                >
                  <span className="text-muted">{label}</span>
                  <span className="font-medium">{value}</span>
                </div>
              ))}
            </div>

            <div className="border-l-2 border-forest bg-sage p-5 text-sm leading-relaxed">
              Course evidence will be sent to the configured AI provider.
              AI findings are advisory and require teacher review.
              CourseBridge does not predict exam questions or student grades.
            </div>
          </section>
        )}

        <div className="mt-10 flex items-center justify-between gap-4 border-t border-stone pt-6">
          {step > 0 ? (
            <button
              type="button"
              onClick={() => setStep(previous => previous - 1)}
              className="inline-flex items-center gap-2 text-sm text-forest"
            >
              <ArrowLeft size={16} aria-hidden="true" />
              Previous
            </button>
          ) : (
            <span className="text-xs text-muted">
              Step 01 of 04
            </span>
          )}

          <button
            type="submit"
            className="inline-flex items-center gap-5 bg-forest px-6 py-4 text-sm font-medium text-white transition-colors hover:bg-ink"
          >
            {step === 3 ? 'Run course audit' : 'Continue'}
            <ArrowRight size={16} aria-hidden="true" />
          </button>
        </div>
      </form>
    </div>
  )
}

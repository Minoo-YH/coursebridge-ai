import type { ReactNode } from 'react'

interface FormFieldProps {
  label: string
  hint?: string
  children: ReactNode
}

export const fieldClass =
  'w-full border border-stone bg-paper px-4 py-3 text-sm text-ink outline-offset-2 transition-colors focus:border-forest'

export function FormField({
  label,
  hint,
  children,
}: FormFieldProps) {
  return (
    <label className="block space-y-2">
      <span className="block text-sm font-medium text-ink">
        {label}
      </span>

      {children}

      {hint && (
        <span className="block text-xs leading-relaxed text-muted">
          {hint}
        </span>
      )}
    </label>
  )
}
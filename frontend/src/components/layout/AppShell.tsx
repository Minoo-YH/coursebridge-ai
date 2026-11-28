import type { ReactNode } from 'react'
import { Logo } from '../brand/Logo'

interface AppShellProps {
  children: ReactNode
}

export function AppShell({ children }: AppShellProps) {
  return (
    <div className="flex min-h-screen flex-col bg-paper text-ink">
      <header className="border-b border-stone">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-6 lg:px-12">
          <Logo />

          <span className="text-[10px] uppercase tracking-[0.2em] text-muted">
            Higher education · AI
          </span>
        </div>
      </header>

      <main
        id="main-content"
        className="mx-auto w-full max-w-7xl flex-1 px-6 py-12 lg:px-12"
      >
        {children}
      </main>

      <footer className="border-t border-stone">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-6 text-xs text-muted lg:px-12">
          <span>© 2026 CourseBridge AI</span>
          <span>Designed for clarity. Powered by evidence.</span>
        </div>
      </footer>
    </div>
  )
}
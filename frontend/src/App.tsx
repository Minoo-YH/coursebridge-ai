import { useState } from 'react'
import { AppShell } from './components/layout/AppShell'
import { HomePage } from './pages/HomePage'
import { AuditPage } from './pages/AuditPage'
import { HistoryPage } from './pages/HistoryPage'

type Page = 'home' | 'audit' | 'history'

function App() {
  const [page, setPage] = useState<Page>('home')

  return (
    <AppShell>
      {import.meta.env.DEV && (
        <nav
          aria-label="Main navigation"
          className="mb-8 flex justify-end gap-6 text-sm text-forest"
        >
          <button
            onClick={() => setPage('home')}
            aria-current={page === 'home' ? 'page' : undefined}
          >
            Overview
          </button>

          <button
            onClick={() => setPage('audit')}
            aria-current={page === 'audit' ? 'page' : undefined}
          >
            New audit
          </button>

          <button
            onClick={() => setPage('history')}
            aria-current={page === 'history' ? 'page' : undefined}
          >
            History
          </button>
        </nav>
      )}

      {page === 'home' && (
        <HomePage onStartAudit={() => setPage('audit')} />
      )}

      {page === 'audit' && (
        <AuditPage onBack={() => setPage('home')} />
      )}

      {page === 'history' && (
        <HistoryPage onBack={() => setPage('home')} />
      )}
    </AppShell>
  )
}

export default App
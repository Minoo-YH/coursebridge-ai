import { useState } from 'react'
import { AppShell } from './components/layout/AppShell'
import { HomePage } from './pages/HomePage'
import { AuditPage } from './pages/AuditPage'

type Page = 'home' | 'audit'

function App() {
  const [page, setPage] = useState<Page>('home')

  return (
    <AppShell>
      {page === 'home' ? (
        <HomePage onStartAudit={() => setPage('audit')} />
      ) : (
        <AuditPage onBack={() => setPage('home')} />
      )}
    </AppShell>
  )
}

export default App
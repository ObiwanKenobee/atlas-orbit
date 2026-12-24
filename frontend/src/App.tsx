import { useState } from 'react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useStore } from './store'
import { useWebSocket } from './hooks/useWebSocket'
import { LoginPage } from './pages/LoginPage'
import { MissionControlPage } from './pages/MissionControlPage'
import { NodesPage } from './pages/NodesPage'
import { WorkloadsPage } from './pages/WorkloadsPage'
import { InferencePage } from './pages/InferencePage'
import { NetworkPage } from './pages/NetworkPage'

const qc = new QueryClient({ defaultOptions: { queries: { retry: 1, staleTime: 2000 } } })

const NAV = [
  { id: 'mission', label: 'Mission Control', icon: '🛰' },
  { id: 'nodes', label: 'Satellite Nodes', icon: '📡' },
  { id: 'workloads', label: 'Workloads', icon: '⚙️' },
  { id: 'network', label: 'Network', icon: '🔗' },
  { id: 'inference', label: 'Edge AI Lab', icon: '🧠' },
]

function Shell() {
  const token = useStore(s => s.token)
  const setToken = useStore(s => s.setToken)
  const [page, setPage] = useState('mission')
  useWebSocket()

  if (!token) return <LoginPage />

  return (
    <div className="flex h-screen overflow-hidden bg-[#0a0e1a]">
      {/* Sidebar */}
      <aside className="w-52 shrink-0 bg-[#0d1117] border-r border-[#1e293b] flex flex-col">
        <div className="px-4 py-4 border-b border-[#1e293b]">
          <div className="text-sm font-mono font-bold text-emerald-400 tracking-widest">ATLAS ORBIT</div>
          <div className="text-xs text-slate-600 mt-0.5">Simulation Platform</div>
        </div>
        <nav className="flex-1 py-3 space-y-0.5 px-2">
          {NAV.map(n => (
            <button key={n.id} onClick={() => setPage(n.id)}
              className={`w-full text-left flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm transition-colors ${
                page === n.id
                  ? 'bg-emerald-950/40 text-emerald-400 border border-emerald-900/50'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-[#111827]'
              }`}>
              <span>{n.icon}</span>
              <span className="font-mono text-xs">{n.label}</span>
            </button>
          ))}
        </nav>
        <div className="px-4 py-3 border-t border-[#1e293b]">
          <button onClick={() => setToken(null)} className="text-xs text-slate-600 hover:text-slate-400">Sign out</button>
        </div>
      </aside>

      {/* Main */}
      <main className="flex-1 overflow-auto">
        {page === 'mission' && <MissionControlPage />}
        {page === 'nodes' && <NodesPage />}
        {page === 'workloads' && <WorkloadsPage />}
        {page === 'network' && <NetworkPage />}
        {page === 'inference' && <InferencePage />}
      </main>
    </div>
  )
}

export default function App() {
  return (
    <QueryClientProvider client={qc}>
      <Shell />
    </QueryClientProvider>
  )
}

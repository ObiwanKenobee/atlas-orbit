import { useState } from 'react'
import { login } from '../lib/api'
import { useStore } from '../store'

export function LoginPage() {
  const setToken = useStore(s => s.setToken)
  const [username, setUsername] = useState('admin')
  const [password, setPassword] = useState('atlas-admin-2024')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const res = await login(username, password)
      setToken(res.data.access_token)
    } catch {
      setError('Invalid credentials')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#0a0e1a]">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <div className="text-3xl font-mono font-bold text-emerald-400 tracking-widest">ATLAS ORBIT</div>
          <div className="text-slate-500 text-sm mt-1">Intelligence Across the Orbital Edge</div>
          <div className="text-xs text-amber-500/70 mt-2 border border-amber-500/20 rounded px-2 py-1">
            SIMULATION ENVIRONMENT — Not real satellite infrastructure
          </div>
        </div>
        <form onSubmit={submit} className="bg-[#111827] border border-[#1e293b] rounded-xl p-6 space-y-4">
          <div>
            <label className="text-xs text-slate-500 uppercase tracking-wider">Username</label>
            <input
              value={username} onChange={e => setUsername(e.target.value)}
              className="w-full mt-1 bg-[#0a0e1a] border border-[#1e293b] rounded px-3 py-2 text-slate-200 font-mono text-sm focus:outline-none focus:border-emerald-500"
            />
          </div>
          <div>
            <label className="text-xs text-slate-500 uppercase tracking-wider">Password</label>
            <input
              type="password" value={password} onChange={e => setPassword(e.target.value)}
              className="w-full mt-1 bg-[#0a0e1a] border border-[#1e293b] rounded px-3 py-2 text-slate-200 font-mono text-sm focus:outline-none focus:border-emerald-500"
            />
          </div>
          {error && <div className="text-red-400 text-xs">{error}</div>}
          <button type="submit" disabled={loading} className="w-full btn-primary py-2">
            {loading ? 'Authenticating…' : 'Access Mission Control'}
          </button>
          <div className="text-xs text-slate-600 text-center">
            Default: admin / atlas-admin-2024 · observer / atlas-observer-2024
          </div>
        </form>
      </div>
    </div>
  )
}

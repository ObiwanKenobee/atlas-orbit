import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { getNodes, failNode, restoreNode, createNode } from '../lib/api'
import type { SimNode } from '../types'

const TYPE_ICON: Record<string, string> = {
  leo_satellite: '🛰', ground_station: '📡', edge_gateway: '🔗', cloud_node: '☁️',
}
const STATUS_COLOR: Record<string, string> = {
  online: 'text-emerald-400', offline: 'text-slate-500',
  degraded: 'text-amber-400', failed: 'text-red-400', maintenance: 'text-blue-400',
}

function Bar({ value, max, color }: { value: number; max: number; color: string }) {
  const pct = max > 0 ? Math.min(100, ((max - value) / max) * 100) : 0
  return (
    <div className="w-full bg-slate-800 rounded-full h-1.5 mt-0.5">
      <div className={`h-1.5 rounded-full ${color}`} style={{ width: `${pct}%` }} />
    </div>
  )
}

export function NodesPage() {
  const qc = useQueryClient()
  const { data: nodes = [], isLoading } = useQuery<SimNode[]>({ queryKey: ['nodes'], queryFn: () => getNodes().then(r => r.data) })
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState({ name: '', node_type: 'leo_satellite', cpu_capacity: 4, memory_capacity: 8192, altitude_km: 550, latitude: 0, longitude: 0, orbital_phase: 0 })

  const fail = useMutation({ mutationFn: failNode, onSuccess: () => qc.invalidateQueries({ queryKey: ['nodes'] }) })
  const restore = useMutation({ mutationFn: restoreNode, onSuccess: () => qc.invalidateQueries({ queryKey: ['nodes'] }) })
  const create = useMutation({
    mutationFn: () => createNode(form),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['nodes'] }); setShowCreate(false) },
  })

  if (isLoading) return <div className="text-slate-500 p-6">Loading nodes…</div>

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-lg font-mono text-slate-100">Satellite Nodes <span className="text-slate-500 text-sm">({nodes.length})</span></h1>
        <button onClick={() => setShowCreate(!showCreate)} className="btn-primary text-sm">+ Add Node</button>
      </div>

      {showCreate && (
        <div className="bg-[#111827] border border-[#1e293b] rounded-lg p-4 grid grid-cols-2 gap-3">
          {[
            ['name', 'Name', 'text'],
            ['cpu_capacity', 'CPU Cores', 'number'],
            ['memory_capacity', 'Memory MB', 'number'],
            ['altitude_km', 'Altitude km', 'number'],
            ['latitude', 'Latitude', 'number'],
            ['longitude', 'Longitude', 'number'],
            ['orbital_phase', 'Orbital Phase°', 'number'],
          ].map(([k, label, type]) => (
            <div key={k}>
              <label className="text-xs text-slate-500">{label}</label>
              <input type={type} value={(form as Record<string, unknown>)[k] as string}
                onChange={e => setForm(f => ({ ...f, [k]: type === 'number' ? +e.target.value : e.target.value }))}
                className="w-full mt-0.5 bg-[#0a0e1a] border border-[#1e293b] rounded px-2 py-1 text-sm text-slate-200 font-mono" />
            </div>
          ))}
          <div>
            <label className="text-xs text-slate-500">Type</label>
            <select value={form.node_type} onChange={e => setForm(f => ({ ...f, node_type: e.target.value }))}
              className="w-full mt-0.5 bg-[#0a0e1a] border border-[#1e293b] rounded px-2 py-1 text-sm text-slate-200">
              {['leo_satellite','ground_station','edge_gateway','cloud_node'].map(t => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div className="col-span-2 flex gap-2">
            <button onClick={() => create.mutate()} className="btn-primary text-sm">Create</button>
            <button onClick={() => setShowCreate(false)} className="btn-secondary text-sm">Cancel</button>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
        {nodes.map(n => (
          <div key={n.id} className="bg-[#111827] border border-[#1e293b] rounded-lg p-4">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <span>{TYPE_ICON[n.node_type]}</span>
                <span className="font-mono text-slate-100 text-sm">{n.name}</span>
              </div>
              <span className={`text-xs font-mono uppercase ${STATUS_COLOR[n.status]}`}>{n.status}</span>
            </div>
            <div className="space-y-2 text-xs">
              <div>
                <div className="flex justify-between text-slate-500">
                  <span>CPU</span><span>{n.cpu_available.toFixed(1)}/{n.cpu_capacity.toFixed(1)} cores free</span>
                </div>
                <Bar value={n.cpu_available} max={n.cpu_capacity} color="bg-cyan-500" />
              </div>
              <div>
                <div className="flex justify-between text-slate-500">
                  <span>Memory</span><span>{(n.memory_available/1024).toFixed(1)}/{(n.memory_capacity/1024).toFixed(1)} GB free</span>
                </div>
                <Bar value={n.memory_available} max={n.memory_capacity} color="bg-emerald-500" />
              </div>
              <div>
                <div className="flex justify-between text-slate-500">
                  <span>Battery</span><span>{n.battery_level.toFixed(1)}%</span>
                </div>
                <Bar value={n.battery_level} max={100} color={n.battery_level > 30 ? 'bg-emerald-500' : 'bg-red-500'} />
              </div>
              <div className="flex justify-between text-slate-500">
                <span>Health</span><span className="text-slate-300">{(n.health_score * 100).toFixed(0)}%</span>
              </div>
              <div className="flex justify-between text-slate-500">
                <span>Temp</span><span className="text-slate-300">{n.temperature?.toFixed(1) ?? '—'}°C</span>
              </div>
            </div>
            <div className="flex gap-2 mt-3">
              <button onClick={() => fail.mutate(n.id)} disabled={n.status === 'failed'} className="btn-danger text-xs flex-1">Fail</button>
              <button onClick={() => restore.mutate(n.id)} disabled={n.status === 'online'} className="btn-primary text-xs flex-1">Restore</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

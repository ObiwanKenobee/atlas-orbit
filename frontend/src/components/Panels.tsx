import { useStore } from '../store'
import { failNode, restoreNode } from '../lib/api'

const TYPE_ICON: Record<string, string> = {
  leo_satellite: '🛰', ground_station: '📡', edge_gateway: '🔗', cloud_node: '☁️',
}
const STATUS_DOT: Record<string, string> = {
  online: 'bg-emerald-400', offline: 'bg-slate-600',
  degraded: 'bg-amber-400', failed: 'bg-red-500', maintenance: 'bg-blue-400',
}

export function EventStream() {
  const events = useStore(s => s.events)

  return (
    <div className="bg-[#111827] border border-[#1e293b] rounded-lg p-3 h-64 overflow-y-auto">
      <div className="text-xs text-slate-500 uppercase tracking-wider mb-2">Event Stream</div>
      {events.length === 0 && <div className="text-slate-600 text-sm">No events yet. Start the simulation.</div>}
      {events.map((e, i) => (
        <div key={i} className="flex items-start gap-2 py-1 border-b border-[#1e293b] last:border-0">
          <span className="text-xs text-slate-600 font-mono w-16 shrink-0">T+{e.sim_time.toFixed(0)}s</span>
          <span className="text-xs font-mono text-cyan-400 w-36 shrink-0">{e.type}</span>
          <span className="text-xs text-slate-400 truncate">
            {Object.entries(e.detail)
              .filter(([k]) => k !== 'sim_time')
              .map(([k, v]) => `${k}=${JSON.stringify(v)}`)
              .join(' ')}
          </span>
        </div>
      ))}
    </div>
  )
}

export function NodeList() {
  const topology = useStore(s => s.topology)
  const selectedId = useStore(s => s.selectedNodeId)
  const setSelected = useStore(s => s.setSelectedNode)

  if (!topology) return <div className="text-slate-500 text-sm">No topology data.</div>

  return (
    <div className="space-y-1">
      {topology.nodes.map(n => (
        <button
          key={n.id}
          onClick={() => setSelected(selectedId === n.id ? null : n.id)}
          className={`w-full text-left flex items-center gap-2 px-3 py-2 rounded-lg border transition-colors ${
            selectedId === n.id
              ? 'border-emerald-500 bg-emerald-950/30'
              : 'border-[#1e293b] bg-[#111827] hover:border-slate-600'
          }`}
        >
          <span className={`w-2 h-2 rounded-full shrink-0 ${STATUS_DOT[n.status]}`} />
          <span className="text-sm">{TYPE_ICON[n.type]}</span>
          <span className="text-sm font-mono text-slate-200 flex-1">{n.name}</span>
          <span className="text-xs text-slate-500">{(n.health_score * 100).toFixed(0)}%</span>
          <span className="text-xs text-slate-600">{(n.cpu_available / n.cpu_capacity * 100).toFixed(0)}% CPU free</span>
        </button>
      ))}
    </div>
  )
}

export function NodeDetail() {
  const topology = useStore(s => s.topology)
  const selectedId = useStore(s => s.selectedNodeId)
  if (!selectedId || !topology) return null
  const node = topology.nodes.find(n => n.id === selectedId)
  if (!node) return null

  const cpuPct = ((1 - node.cpu_available / node.cpu_capacity) * 100).toFixed(1)
  const memPct = ((1 - node.memory_available / node.memory_capacity) * 100).toFixed(1)

  return (
    <div className="bg-[#111827] border border-[#1e293b] rounded-lg p-4 mt-2">
      <div className="flex items-center justify-between mb-3">
        <div>
          <div className="font-mono text-slate-100 font-semibold">{node.name}</div>
          <div className="text-xs text-slate-500">{node.type} · {node.status}</div>
        </div>
        <div className="flex gap-2">
          <button onClick={() => failNode(node.id)} className="btn-danger text-xs">Fail</button>
          <button onClick={() => restoreNode(node.id)} className="btn-primary text-xs">Restore</button>
        </div>
      </div>
      <div className="grid grid-cols-2 gap-2 text-xs">
        {[
          ['CPU', `${cpuPct}% used`],
          ['Memory', `${memPct}% used`],
          ['Battery', `${node.battery_level.toFixed(1)}%`],
          ['Health', `${(node.health_score * 100).toFixed(0)}%`],
          ['Temp', `${node.temperature.toFixed(1)}°C`],
          ['Lat/Lon', `${node.latitude.toFixed(1)}° / ${node.longitude.toFixed(1)}°`],
          ['Altitude', `${node.altitude_km} km`],
          ['Orbital Phase', `${node.orbital_phase.toFixed(1)}°`],
        ].map(([k, v]) => (
          <div key={k} className="flex justify-between border-b border-[#1e293b] pb-1">
            <span className="text-slate-500">{k}</span>
            <span className="text-slate-300 font-mono">{v}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

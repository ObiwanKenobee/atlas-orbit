import { useStore } from '../store'

const STATUS_COLOR: Record<string, string> = {
  online: 'text-emerald-400', offline: 'text-slate-500',
  degraded: 'text-amber-400', failed: 'text-red-500', maintenance: 'text-blue-400',
}

function Stat({ label, value, sub }: { label: string; value: string | number; sub?: string }) {
  return (
    <div className="bg-[#111827] border border-[#1e293b] rounded-lg p-3 min-w-[110px]">
      <div className="text-xs text-slate-500 uppercase tracking-wider mb-1">{label}</div>
      <div className="text-xl font-mono font-semibold text-slate-100">{value}</div>
      {sub && <div className="text-xs text-slate-500 mt-0.5">{sub}</div>}
    </div>
  )
}

export function MetricsBar() {
  const m = useStore(s => s.metrics)
  if (!m) return <div className="text-slate-500 text-sm">Waiting for simulation data…</div>

  const simTime = `T+${Math.floor(m.sim_time / 3600).toString().padStart(2,'0')}:${Math.floor((m.sim_time % 3600)/60).toString().padStart(2,'0')}:${Math.floor(m.sim_time % 60).toString().padStart(2,'0')}`

  return (
    <div className="flex flex-wrap gap-2">
      <Stat label="Sim Time" value={simTime} sub={`Tick ${m.tick}`} />
      <Stat label="Nodes" value={`${m.nodes_online}/${m.nodes_total}`} sub={`${m.nodes_failed} failed`} />
      <Stat label="Links" value={`${m.links_active}/${m.links_total}`} sub="active" />
      <Stat label="Workloads" value={m.workloads_running} sub={`${m.workloads_pending} pending`} />
      <Stat label="Completed" value={m.workloads_completed} sub={`${m.workloads_failed} failed`} />
      <Stat label="Latency" value={`${m.avg_latency_ms.toFixed(0)}ms`} sub="avg" />
      <Stat label="Bandwidth" value={`${m.total_bandwidth_mbps.toFixed(0)}`} sub="Mbps total" />
      <Stat label="CPU Util" value={`${(m.cpu_utilization * 100).toFixed(1)}%`} sub="avg online" />
      <Stat label="Mem Util" value={`${(m.memory_utilization * 100).toFixed(1)}%`} sub="avg online" />
      <div className="bg-[#111827] border border-[#1e293b] rounded-lg p-3 min-w-[110px]">
        <div className="text-xs text-slate-500 uppercase tracking-wider mb-1">Status</div>
        <div className={`text-xl font-mono font-semibold uppercase ${STATUS_COLOR[m.status] ?? 'text-slate-300'}`}>{m.status}</div>
        <div className="text-xs text-slate-500 mt-0.5">{m.scenario}</div>
      </div>
    </div>
  )
}

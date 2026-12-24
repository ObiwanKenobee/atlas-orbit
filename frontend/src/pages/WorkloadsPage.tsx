import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { getWorkloads, createWorkload, cancelWorkload, getWorkloadCatalogue } from '../lib/api'
import { getNodes } from '../lib/api'
import type { WorkloadDeployment } from '../types'

const STATUS_COLOR: Record<string, string> = {
  queued: 'text-slate-400', scheduled: 'text-blue-400', deploying: 'text-cyan-400',
  running: 'text-emerald-400', completed: 'text-emerald-600',
  failed: 'text-red-400', cancelled: 'text-slate-600',
  retrying: 'text-amber-400', suspended: 'text-purple-400',
}

export function WorkloadsPage() {
  const qc = useQueryClient()
  const { data: workloads = [] } = useQuery<WorkloadDeployment[]>({
    queryKey: ['workloads'], queryFn: () => getWorkloads().then(r => r.data),
    refetchInterval: 3000,
  })
  const { data: catalogue = [] } = useQuery({ queryKey: ['catalogue'], queryFn: () => getWorkloadCatalogue().then(r => r.data) })
  const { data: nodes = [] } = useQuery({ queryKey: ['nodes'], queryFn: () => getNodes().then(r => r.data) })

  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState({
    name: 'obs-classify-001', workload_type: 'earth_obs_classification',
    cpu_required: 0.5, memory_required: 256, storage_required: 128,
    priority: 5, expected_duration_seconds: 30, retry_limit: 3,
    semantic_importance: 0.5, scheduling_policy: 'resource_aware',
    deadline_seconds: '',
  })

  const create = useMutation({
    mutationFn: () => createWorkload({ ...form, deadline_seconds: form.deadline_seconds ? +form.deadline_seconds : null }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['workloads'] }); setShowCreate(false) },
  })
  const cancel = useMutation({ mutationFn: cancelWorkload, onSuccess: () => qc.invalidateQueries({ queryKey: ['workloads'] }) })

  const running = workloads.filter(w => w.status === 'running').length
  const pending = workloads.filter(w => w.status === 'queued').length
  const completed = workloads.filter(w => w.status === 'completed').length
  const failed = workloads.filter(w => w.status === 'failed').length

  return (
    <div className="p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-lg font-mono text-slate-100">Workload Orchestrator</h1>
        <button onClick={() => setShowCreate(!showCreate)} className="btn-primary text-sm">+ Deploy Workload</button>
      </div>

      <div className="flex gap-3 flex-wrap">
        {[['Running', running, 'text-emerald-400'], ['Pending', pending, 'text-amber-400'], ['Completed', completed, 'text-slate-400'], ['Failed', failed, 'text-red-400']].map(([l, v, c]) => (
          <div key={l as string} className="bg-[#111827] border border-[#1e293b] rounded-lg px-4 py-2">
            <div className={`text-xl font-mono font-bold ${c}`}>{v}</div>
            <div className="text-xs text-slate-500">{l}</div>
          </div>
        ))}
      </div>

      {showCreate && (
        <div className="bg-[#111827] border border-[#1e293b] rounded-lg p-4 grid grid-cols-2 gap-3">
          <div className="col-span-2">
            <label className="text-xs text-slate-500">Name</label>
            <input value={form.name} onChange={e => setForm(f => ({ ...f, name: e.target.value }))}
              className="w-full mt-0.5 bg-[#0a0e1a] border border-[#1e293b] rounded px-2 py-1 text-sm text-slate-200 font-mono" />
          </div>
          <div>
            <label className="text-xs text-slate-500">Type</label>
            <select value={form.workload_type} onChange={e => setForm(f => ({ ...f, workload_type: e.target.value }))}
              className="w-full mt-0.5 bg-[#0a0e1a] border border-[#1e293b] rounded px-2 py-1 text-sm text-slate-200">
              {(catalogue as Array<{type: string}>).map((c) => <option key={c.type} value={c.type}>{c.type}</option>)}
            </select>
          </div>
          <div>
            <label className="text-xs text-slate-500">Scheduling Policy</label>
            <select value={form.scheduling_policy} onChange={e => setForm(f => ({ ...f, scheduling_policy: e.target.value }))}
              className="w-full mt-0.5 bg-[#0a0e1a] border border-[#1e293b] rounded px-2 py-1 text-sm text-slate-200">
              {['round_robin','least_loaded','resource_aware','latency_aware','deadline_aware','semantic_aware'].map(p => <option key={p} value={p}>{p}</option>)}
            </select>
          </div>
          {[['cpu_required','CPU Cores','number'],['memory_required','Memory MB','number'],['priority','Priority (1-10)','number'],['expected_duration_seconds','Duration (s)','number'],['semantic_importance','Semantic Importance (0-1)','number'],['deadline_seconds','Deadline (s, optional)','number']].map(([k,l,t]) => (
            <div key={k as string}>
              <label className="text-xs text-slate-500">{l}</label>
              <input type={t as string} value={(form as Record<string,unknown>)[k as string] as string}
                onChange={e => setForm(f => ({ ...f, [k as string]: e.target.value }))}
                className="w-full mt-0.5 bg-[#0a0e1a] border border-[#1e293b] rounded px-2 py-1 text-sm text-slate-200 font-mono" />
            </div>
          ))}
          <div className="col-span-2 flex gap-2">
            <button onClick={() => create.mutate()} className="btn-primary text-sm">Deploy</button>
            <button onClick={() => setShowCreate(false)} className="btn-secondary text-sm">Cancel</button>
          </div>
        </div>
      )}

      <div className="space-y-2">
        {workloads.length === 0 && <div className="text-slate-500 text-sm">No workloads deployed. Click Deploy Workload to begin.</div>}
        {workloads.map(w => (
          <div key={w.deployment_id} className="bg-[#111827] border border-[#1e293b] rounded-lg px-4 py-3 flex items-start gap-4">
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2">
                <span className={`text-xs font-mono uppercase font-semibold ${STATUS_COLOR[w.status]}`}>{w.status}</span>
                <span className="text-sm text-slate-200 font-mono truncate">{w.deployment_id.slice(0,8)}…</span>
                <span className="text-xs text-slate-500">{w.scheduling_policy}</span>
              </div>
              {w.scheduling_rationale && (
                <div className="text-xs text-slate-500 mt-1 truncate">{w.scheduling_rationale}</div>
              )}
              {w.error_message && (
                <div className="text-xs text-red-400 mt-1">{w.error_message}</div>
              )}
            </div>
            <div className="text-xs text-slate-500 shrink-0">
              {w.node_id ? `→ ${(nodes as Array<{id:string;name:string}>).find(n => n.id === w.node_id)?.name ?? w.node_id.slice(0,8)}` : 'unassigned'}
            </div>
            {['queued','running','scheduled'].includes(w.status) && (
              <button onClick={() => cancel.mutate(w.deployment_id)} className="btn-danger text-xs shrink-0">Cancel</button>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}

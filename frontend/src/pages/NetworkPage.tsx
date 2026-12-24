import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { getLinks, updateLink, partitionNetwork, getNodes } from '../lib/api'

export function NetworkPage() {
  const qc = useQueryClient()
  const { data: links = [] } = useQuery({ queryKey: ['links'], queryFn: () => getLinks().then(r => r.data), refetchInterval: 3000 })
  const { data: nodes = [] } = useQuery({ queryKey: ['nodes'], queryFn: () => getNodes().then(r => r.data) })
  const [partitionIds, setPartitionIds] = useState<string[]>([])

  const update = useMutation({ mutationFn: ({ id, data }: { id: string; data: object }) => updateLink(id, data), onSuccess: () => qc.invalidateQueries({ queryKey: ['links'] }) })
  const partition = useMutation({ mutationFn: () => partitionNetwork(partitionIds), onSuccess: () => qc.invalidateQueries({ queryKey: ['links'] }) })

  const nodeName = (id: string) => (nodes as Array<{id:string;name:string}>).find(n => n.id === id)?.name ?? id.slice(0,8)

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-lg font-mono text-slate-100">Network Simulator</h1>

      {/* Partition tool */}
      <div className="bg-[#111827] border border-[#1e293b] rounded-lg p-4 space-y-3">
        <div className="text-sm font-mono text-slate-300">Network Partition</div>
        <div className="text-xs text-slate-500">Select nodes to isolate. All cross-partition links will be disabled.</div>
        <div className="flex flex-wrap gap-2">
          {(nodes as Array<{id:string;name:string;status:string}>).map(n => (
            <button key={n.id}
              onClick={() => setPartitionIds(ids => ids.includes(n.id) ? ids.filter(i => i !== n.id) : [...ids, n.id])}
              className={`px-3 py-1 text-xs rounded border font-mono ${partitionIds.includes(n.id) ? 'border-red-500 text-red-400 bg-red-950/20' : 'border-[#1e293b] text-slate-400 hover:border-slate-500'}`}>
              {n.name}
            </button>
          ))}
        </div>
        <button onClick={() => partition.mutate()} disabled={partitionIds.length === 0} className="btn-danger text-sm">
          Partition {partitionIds.length} node(s)
        </button>
      </div>

      {/* Links table */}
      <div className="bg-[#111827] border border-[#1e293b] rounded-lg p-4">
        <div className="text-sm font-mono text-slate-300 mb-3">Communication Links ({(links as unknown[]).length})</div>
        <div className="overflow-x-auto">
          <table className="w-full text-xs font-mono">
            <thead>
              <tr className="text-slate-500 border-b border-[#1e293b]">
                {['Source','Target','Latency ms','Bandwidth Mbps','Jitter ms','Packet Loss','Status','Actions'].map(h => (
                  <th key={h} className="text-left pb-2 pr-3">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {(links as Array<{id:string;source_node_id:string;target_node_id:string;latency_ms:number;bandwidth_mbps:number;jitter_ms:number;packet_loss:number;is_active:boolean}>).map(l => (
                <tr key={l.id} className="border-b border-[#1e293b] hover:bg-[#0a0e1a]">
                  <td className="py-2 pr-3 text-slate-300">{nodeName(l.source_node_id)}</td>
                  <td className="py-2 pr-3 text-slate-300">{nodeName(l.target_node_id)}</td>
                  <td className="py-2 pr-3">
                    <input type="number" defaultValue={l.latency_ms} onBlur={e => update.mutate({ id: l.id, data: { latency_ms: +e.target.value } })}
                      className="w-16 bg-[#0a0e1a] border border-[#1e293b] rounded px-1 py-0.5 text-slate-200" />
                  </td>
                  <td className="py-2 pr-3">
                    <input type="number" defaultValue={l.bandwidth_mbps} onBlur={e => update.mutate({ id: l.id, data: { bandwidth_mbps: +e.target.value } })}
                      className="w-20 bg-[#0a0e1a] border border-[#1e293b] rounded px-1 py-0.5 text-slate-200" />
                  </td>
                  <td className="py-2 pr-3">
                    <input type="number" defaultValue={l.jitter_ms} onBlur={e => update.mutate({ id: l.id, data: { jitter_ms: +e.target.value } })}
                      className="w-14 bg-[#0a0e1a] border border-[#1e293b] rounded px-1 py-0.5 text-slate-200" />
                  </td>
                  <td className="py-2 pr-3">
                    <input type="number" step="0.01" defaultValue={l.packet_loss} onBlur={e => update.mutate({ id: l.id, data: { packet_loss: +e.target.value } })}
                      className="w-16 bg-[#0a0e1a] border border-[#1e293b] rounded px-1 py-0.5 text-slate-200" />
                  </td>
                  <td className="py-2 pr-3">
                    <span className={l.is_active ? 'text-emerald-400' : 'text-red-400'}>{l.is_active ? 'Active' : 'Down'}</span>
                  </td>
                  <td className="py-2 pr-3">
                    <button onClick={() => update.mutate({ id: l.id, data: { is_active: !l.is_active } })}
                      className={`text-xs px-2 py-0.5 rounded border ${l.is_active ? 'border-red-500 text-red-400' : 'border-emerald-500 text-emerald-400'}`}>
                      {l.is_active ? 'Disable' : 'Enable'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

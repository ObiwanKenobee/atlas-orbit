import { useQuery, useMutation } from '@tanstack/react-query'
import { useState } from 'react'
import { runInference, getInferenceResults, getInferenceSample } from '../lib/api'
import { getNodes } from '../lib/api'
import type { InferenceResult } from '../types'

const CLASS_COLOR: Record<string, string> = {
  vegetation: 'text-emerald-400', water: 'text-cyan-400',
  urban: 'text-amber-400', cloud: 'text-slate-300',
}
const CLASS_ICON: Record<string, string> = {
  vegetation: '🌿', water: '💧', urban: '🏙', cloud: '☁️',
}

export function InferencePage() {
  const { data: nodes = [] } = useQuery({ queryKey: ['nodes'], queryFn: () => getNodes().then(r => r.data) })
  const { data: results = [], refetch } = useQuery<InferenceResult[]>({
    queryKey: ['inference-results'], queryFn: () => getInferenceResults().then(r => r.data),
  })
  const { data: sample } = useQuery({ queryKey: ['sample'], queryFn: () => getInferenceSample().then(r => r.data) })

  const [selectedNode, setSelectedNode] = useState('')
  const [lastResult, setLastResult] = useState<Record<string, unknown> | null>(null)

  const infer = useMutation({
    mutationFn: () => runInference(selectedNode),
    onSuccess: (res) => { setLastResult(res.data); refetch() },
  })

  // Group results by node for comparison
  const byNode = results.reduce((acc, r) => {
    if (!acc[r.node_id]) acc[r.node_id] = []
    acc[r.node_id].push(r)
    return acc
  }, {} as Record<string, InferenceResult[]>)

  const nodeLatencyAvg = (nodeId: string) => {
    const rs = byNode[nodeId] ?? []
    return rs.length ? rs.reduce((s, r) => s + r.inference_latency_ms, 0) / rs.length : 0
  }

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-lg font-mono text-slate-100">Edge AI Inference Lab</h1>
      <div className="text-xs text-amber-500/70 border border-amber-500/20 rounded px-3 py-2">
        SIMULATION — Inference runs a local scikit-learn RandomForest on synthetic Earth-observation feature vectors. Not real satellite data.
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Run inference */}
        <div className="bg-[#111827] border border-[#1e293b] rounded-lg p-4 space-y-4">
          <div className="text-sm font-mono text-slate-300">Run Inference</div>
          <div>
            <label className="text-xs text-slate-500">Target Node</label>
            <select value={selectedNode} onChange={e => setSelectedNode(e.target.value)}
              className="w-full mt-1 bg-[#0a0e1a] border border-[#1e293b] rounded px-2 py-1.5 text-sm text-slate-200">
              <option value="">— select node —</option>
              {(nodes as Array<{id:string;name:string;status:string}>).filter(n => n.status === 'online').map(n => (
                <option key={n.id} value={n.id}>{n.name}</option>
              ))}
            </select>
          </div>
          {sample && (
            <div>
              <div className="text-xs text-slate-500 mb-1">Synthetic observation features (auto-generated)</div>
              <div className="bg-[#0a0e1a] rounded p-2 text-xs font-mono text-slate-400 flex flex-wrap gap-1">
                {(sample as {feature_names: string[]; features: number[]}).feature_names.map((name: string, i: number) => (
                  <span key={name} className="border border-[#1e293b] rounded px-1.5 py-0.5">
                    {name}={((sample as {features: number[]}).features[i]).toFixed(3)}
                  </span>
                ))}
              </div>
            </div>
          )}
          <button onClick={() => infer.mutate()} disabled={!selectedNode || infer.isPending} className="btn-primary w-full">
            {infer.isPending ? 'Running…' : '▶ Run Inference'}
          </button>

          {lastResult && (
            <div className="bg-[#0a0e1a] border border-[#1e293b] rounded-lg p-4 space-y-2">
              <div className="flex items-center gap-3">
                <span className="text-3xl">{CLASS_ICON[lastResult.predicted_class as string]}</span>
                <div>
                  <div className={`text-lg font-mono font-bold ${CLASS_COLOR[lastResult.predicted_class as string]}`}>
                    {(lastResult.predicted_class as string).toUpperCase()}
                  </div>
                  <div className="text-xs text-slate-500">Confidence: {((lastResult.confidence as number) * 100).toFixed(1)}%</div>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-2 text-xs">
                {[
                  ['Total Latency', `${(lastResult.inference_latency_ms as number).toFixed(1)}ms`],
                  ['Model Inference', `${((lastResult.latency_breakdown as Record<string,number>)?.model_inference_ms ?? 0).toFixed(2)}ms`],
                  ['Network Overhead', `${((lastResult.latency_breakdown as Record<string,number>)?.network_overhead_ms ?? 0).toFixed(0)}ms`],
                  ['Semantic Importance', `${((lastResult.semantic_importance as number) * 100).toFixed(1)}%`],
                  ['Node', lastResult.node_name as string],
                  ['Model', lastResult.model_version as string],
                ].map(([k, v]) => (
                  <div key={k} className="flex justify-between border-b border-[#1e293b] pb-1">
                    <span className="text-slate-500">{k}</span>
                    <span className="text-slate-300 font-mono">{v}</span>
                  </div>
                ))}
              </div>
              <div className="text-xs text-slate-600 mt-1">
                Probabilities: {Object.entries(lastResult.probabilities as Record<string,number>).map(([k,v]) => `${k}=${(v*100).toFixed(1)}%`).join(' · ')}
              </div>
            </div>
          )}
        </div>

        {/* Node comparison */}
        <div className="bg-[#111827] border border-[#1e293b] rounded-lg p-4 space-y-3">
          <div className="text-sm font-mono text-slate-300">Inference Latency by Node Type</div>
          <div className="text-xs text-slate-500">Latency includes simulated network overhead per node type.</div>
          {Object.entries(byNode).length === 0 && <div className="text-slate-600 text-sm">Run inference on multiple nodes to compare.</div>}
          {Object.entries(byNode).map(([nodeId, rs]) => {
            const node = (nodes as Array<{id:string;name:string;node_type:string}>).find(n => n.id === nodeId)
            const avg = nodeLatencyAvg(nodeId)
            return (
              <div key={nodeId} className="border border-[#1e293b] rounded p-3">
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-300 font-mono">{node?.name ?? nodeId.slice(0,8)}</span>
                  <span className="text-slate-500">{node?.node_type} · {rs.length} runs</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-slate-500">Avg latency</span>
                  <span className="text-cyan-400 font-mono">{avg.toFixed(1)}ms</span>
                </div>
                <div className="w-full bg-slate-800 rounded-full h-1.5 mt-1">
                  <div className="h-1.5 rounded-full bg-cyan-500" style={{ width: `${Math.min(100, avg / 5)}%` }} />
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Results table */}
      <div className="bg-[#111827] border border-[#1e293b] rounded-lg p-4">
        <div className="text-sm font-mono text-slate-300 mb-3">Recent Inference Results</div>
        <div className="overflow-x-auto">
          <table className="w-full text-xs font-mono">
            <thead>
              <tr className="text-slate-500 border-b border-[#1e293b]">
                {['Time','Node','Class','Confidence','Latency ms','Semantic Imp.','Model'].map(h => (
                  <th key={h} className="text-left pb-2 pr-4">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {results.slice(0, 20).map(r => (
                <tr key={r.id} className="border-b border-[#1e293b] hover:bg-[#0a0e1a]">
                  <td className="py-1.5 pr-4 text-slate-500">{new Date(r.created_at).toLocaleTimeString()}</td>
                  <td className="py-1.5 pr-4 text-slate-300">{(nodes as Array<{id:string;name:string}>).find(n => n.id === r.node_id)?.name ?? r.node_id.slice(0,8)}</td>
                  <td className={`py-1.5 pr-4 ${CLASS_COLOR[r.predicted_class]}`}>{r.predicted_class}</td>
                  <td className="py-1.5 pr-4 text-slate-300">{(r.confidence * 100).toFixed(1)}%</td>
                  <td className="py-1.5 pr-4 text-cyan-400">{r.inference_latency_ms.toFixed(1)}</td>
                  <td className="py-1.5 pr-4 text-slate-300">{(r.semantic_importance * 100).toFixed(1)}%</td>
                  <td className="py-1.5 pr-4 text-slate-500">{r.model_version}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

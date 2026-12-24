import { useMemo } from 'react'
import ReactFlow, {
  Background, Controls, MiniMap,
  type Node, type Edge,
} from 'reactflow'
import 'reactflow/dist/style.css'
import { useStore } from '../store'
import type { TopologyNode } from '../types'

const TYPE_COLOR: Record<string, string> = {
  leo_satellite: '#06b6d4',
  ground_station: '#10b981',
  edge_gateway: '#f59e0b',
  cloud_node: '#8b5cf6',
}
const STATUS_BORDER: Record<string, string> = {
  online: '#10b981', offline: '#475569',
  degraded: '#f59e0b', failed: '#ef4444', maintenance: '#3b82f6',
}

function nodePosition(n: TopologyNode, index: number): { x: number; y: number } {
  if (n.type === 'leo_satellite') {
    const angle = (n.orbital_phase / 360) * 2 * Math.PI
    return { x: 400 + Math.cos(angle) * 280, y: 250 + Math.sin(angle) * 180 }
  }
  if (n.type === 'ground_station') {
    const slots = [{ x: 100, y: 420 }, { x: 700, y: 420 }]
    const idx = index % slots.length
    return slots[idx]
  }
  if (n.type === 'edge_gateway') return { x: 400, y: 480 }
  return { x: 400, y: 560 } // cloud
}

export function TopologyGraph() {
  const topology = useStore(s => s.topology)
  const selectedId = useStore(s => s.selectedNodeId)
  const setSelected = useStore(s => s.setSelectedNode)

  const { nodes: rfNodes, edges: rfEdges } = useMemo(() => {
    if (!topology) return { nodes: [], edges: [] }

    const typeCounters: Record<string, number> = {}
    const nodes: Node[] = topology.nodes.map(n => {
      typeCounters[n.type] = (typeCounters[n.type] ?? 0)
      const idx = typeCounters[n.type]++
      const pos = nodePosition(n, idx)
      return {
        id: n.id,
        position: pos,
        selected: n.id === selectedId,
        data: { label: n.name, node: n },
        style: {
          background: '#1a2235',
          border: `2px solid ${STATUS_BORDER[n.status] ?? '#475569'}`,
          borderRadius: 8,
          padding: '6px 10px',
          color: TYPE_COLOR[n.type],
          fontSize: 11,
          fontFamily: 'monospace',
          minWidth: 100,
          cursor: 'pointer',
          boxShadow: n.id === selectedId ? `0 0 12px ${TYPE_COLOR[n.type]}66` : 'none',
        },
      }
    })

    const edges: Edge[] = topology.links.map(l => ({
      id: l.id,
      source: l.source,
      target: l.target,
      animated: l.is_active,
      style: {
        stroke: l.is_active ? '#334155' : '#1e293b',
        strokeWidth: l.is_active ? 1.5 : 1,
        strokeDasharray: l.is_active ? undefined : '4 4',
      },
      label: l.is_active ? `${l.latency_ms.toFixed(0)}ms` : '✗',
      labelStyle: { fill: '#64748b', fontSize: 9, fontFamily: 'monospace' },
      labelBgStyle: { fill: '#0a0e1a', fillOpacity: 0.8 },
    }))

    return { nodes, edges }
  }, [topology, selectedId])

  return (
    <div className="w-full h-full bg-[#0a0e1a] rounded-lg overflow-hidden border border-[#1e293b]">
      <ReactFlow
        nodes={rfNodes}
        edges={rfEdges}
        onNodeClick={(_, node) => setSelected(node.id)}
        fitView
        fitViewOptions={{ padding: 0.2 }}
        nodesDraggable={false}
        nodesConnectable={false}
        elementsSelectable={true}
        proOptions={{ hideAttribution: true }}
      >
        <Background color="#1e293b" gap={24} size={1} />
        <Controls style={{ background: '#111827', border: '1px solid #1e293b' }} />
        <MiniMap
          style={{ background: '#111827', border: '1px solid #1e293b' }}
          nodeColor={n => TYPE_COLOR[(n.data as { node: TopologyNode }).node?.type] ?? '#475569'}
        />
      </ReactFlow>
    </div>
  )
}

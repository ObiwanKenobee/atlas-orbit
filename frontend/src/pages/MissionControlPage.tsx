import { useStore } from '../store'
import { MetricsBar } from '../components/MetricsBar'
import { SimControls } from '../components/SimControls'
import { TopologyGraph } from '../components/TopologyGraph'
import { EventStream, NodeList, NodeDetail } from '../components/Panels'

export function MissionControlPage() {
  const wsConnected = useStore(s => s.wsConnected)
  const metrics = useStore(s => s.metrics)

  return (
    <div className="flex flex-col h-full gap-4 p-4 overflow-auto">
      {/* Controls row */}
      <div className="flex items-center justify-between flex-wrap gap-3">
        <SimControls />
        <div className="flex items-center gap-2 text-xs">
          <span className={`w-2 h-2 rounded-full ${wsConnected ? 'bg-emerald-400' : 'bg-red-500'}`} />
          <span className="text-slate-500">{wsConnected ? 'Live' : 'Reconnecting…'}</span>
          {metrics && <span className="text-slate-600 font-mono">Seed: {metrics.seed}</span>}
        </div>
      </div>

      {/* Metrics */}
      <MetricsBar />

      {/* Main content */}
      <div className="flex gap-4 flex-1 min-h-0">
        {/* Topology */}
        <div className="flex-1 min-h-[400px]">
          <TopologyGraph />
        </div>

        {/* Right panel */}
        <div className="w-72 flex flex-col gap-3 overflow-y-auto">
          <div className="bg-[#111827] border border-[#1e293b] rounded-lg p-3">
            <div className="text-xs text-slate-500 uppercase tracking-wider mb-2">Nodes</div>
            <NodeList />
          </div>
          <NodeDetail />
        </div>
      </div>

      {/* Event stream */}
      <EventStream />
    </div>
  )
}

import { create } from 'zustand'
import type { SimMetrics, Topology, SimEvent, WorkloadDeployment } from '../types'

interface AppState {
  token: string | null
  metrics: SimMetrics | null
  topology: Topology | null
  events: SimEvent[]
  workloads: WorkloadDeployment[]
  selectedNodeId: string | null
  wsConnected: boolean

  setToken: (t: string | null) => void
  setMetrics: (m: SimMetrics) => void
  setTopology: (t: Topology) => void
  addEvent: (e: SimEvent) => void
  setWorkloads: (w: WorkloadDeployment[]) => void
  setSelectedNode: (id: string | null) => void
  setWsConnected: (v: boolean) => void
}

export const useStore = create<AppState>((set) => ({
  token: localStorage.getItem('atlas_token'),
  metrics: null,
  topology: null,
  events: [],
  workloads: [],
  selectedNodeId: null,
  wsConnected: false,

  setToken: (t) => {
    if (t) localStorage.setItem('atlas_token', t)
    else localStorage.removeItem('atlas_token')
    set({ token: t })
  },
  setMetrics: (m) => set({ metrics: m }),
  setTopology: (t) => set({ topology: t }),
  addEvent: (e) => set((s) => ({ events: [e, ...s.events].slice(0, 200) })),
  setWorkloads: (w) => set({ workloads: w }),
  setSelectedNode: (id) => set({ selectedNodeId: id }),
  setWsConnected: (v) => set({ wsConnected: v }),
}))

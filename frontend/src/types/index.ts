export type NodeType = 'leo_satellite' | 'ground_station' | 'edge_gateway' | 'cloud_node'
export type NodeStatus = 'online' | 'offline' | 'degraded' | 'failed' | 'maintenance'
export type WorkloadStatus = 'queued' | 'scheduled' | 'deploying' | 'running' | 'completed' | 'failed' | 'cancelled' | 'retrying' | 'suspended'
export type SimStatus = 'idle' | 'running' | 'paused'

export interface SimNode {
  id: string
  name: string
  node_type: NodeType
  status: NodeStatus
  cpu_capacity: number
  cpu_available: number
  memory_capacity: number
  memory_available: number
  battery_level: number
  health_score: number
  temperature: number
  latitude: number
  longitude: number
  altitude_km: number
  orbital_phase: number
  operator_id: string | null
  created_at: string
}

export interface TopologyNode {
  id: string; name: string; type: NodeType; status: NodeStatus
  health_score: number; latitude: number; longitude: number
  altitude_km: number; orbital_phase: number
  cpu_available: number; cpu_capacity: number
  memory_available: number; memory_capacity: number
  battery_level: number; temperature: number
}

export interface TopologyLink {
  id: string; source: string; target: string
  latency_ms: number; bandwidth_mbps: number
  packet_loss: number; is_active: boolean
}

export interface Topology {
  nodes: TopologyNode[]
  links: TopologyLink[]
}

export interface SimMetrics {
  sim_time: number; tick: number; status: SimStatus
  nodes_total: number; nodes_online: number; nodes_offline: number
  nodes_degraded: number; nodes_failed: number
  links_active: number; links_total: number
  workloads_running: number; workloads_pending: number
  workloads_completed: number; workloads_failed: number
  avg_latency_ms: number; avg_packet_loss: number
  total_bandwidth_mbps: number
  cpu_utilization: number; memory_utilization: number
  speed_multiplier: number; scenario: string; seed: number
}

export interface WorkloadDeployment {
  deployment_id: string; workload_id: string
  node_id: string | null; status: WorkloadStatus
  scheduling_policy: string; scheduling_rationale: string | null
  retry_count: number; queued_at: string
  started_at: string | null; completed_at: string | null
  error_message: string | null
}

export interface InferenceResult {
  id: string; node_id: string; predicted_class: string
  confidence: number; inference_latency_ms: number
  semantic_importance: number; model_version: string; created_at: string
}

export interface SimEvent {
  sim_time: number; type: string; detail: Record<string, unknown>
}

"""
ATLAS ORBIT Simulation Engine
Discrete-event simulation with virtual time.
All metrics are computed from simulation state — not fabricated.
"""
import asyncio
import random
import math
import time
from datetime import datetime, timezone
from typing import Optional
from dataclasses import dataclass, field

from app.models.db import NodeStatus, WorkloadStatus, SimulationStatus


@dataclass
class SimNode:
    id: str
    name: str
    node_type: str
    cpu_capacity: float
    cpu_available: float
    memory_capacity: float
    memory_available: float
    storage_capacity: float
    storage_available: float
    power_budget: float
    battery_level: float
    status: NodeStatus
    health_score: float
    latitude: float
    longitude: float
    altitude_km: float
    orbital_phase: float  # degrees 0-360
    temperature: float = 20.0
    last_heartbeat: Optional[float] = None  # sim_time


@dataclass
class SimLink:
    id: str
    source_id: str
    target_id: str
    base_latency_ms: float
    bandwidth_mbps: float
    jitter_ms: float
    packet_loss: float
    is_active: bool = True

    def effective_latency(self, rng: random.Random) -> float:
        if not self.is_active:
            return float("inf")
        jitter = rng.gauss(0, self.jitter_ms)
        return max(1.0, self.base_latency_ms + jitter)

    def effective_packet_loss(self, rng: random.Random) -> float:
        return min(1.0, max(0.0, self.packet_loss + rng.gauss(0, 0.005)))


@dataclass
class SimWorkload:
    id: str
    deployment_id: str
    name: str
    workload_type: str
    cpu_required: float
    memory_required: float
    storage_required: float
    priority: int
    deadline_seconds: Optional[float]
    expected_duration: float
    retry_limit: int
    semantic_importance: float
    status: WorkloadStatus = WorkloadStatus.QUEUED
    assigned_node_id: Optional[str] = None
    queued_at: float = 0.0
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    retry_count: int = 0
    scheduling_rationale: str = ""
    error_message: str = ""


@dataclass
class SimEvent:
    sim_time: float
    event_type: str
    detail: dict = field(default_factory=dict)


class SimulationEngine:
    """
    Virtual-time discrete-event simulation engine.
    Tick-driven: each call to step() advances sim_time by tick_duration.
    Random seed ensures reproducibility.
    """

    def __init__(self, seed: int = 42, tick_duration: float = 5.0):
        self.seed = seed
        self.tick_duration = tick_duration  # simulated seconds per tick
        self.rng = random.Random(seed)
        self.sim_time: float = 0.0
        self.tick: int = 0
        self.status: SimulationStatus = SimulationStatus.IDLE
        self.speed_multiplier: float = 1.0
        self.scenario: str = "SCENARIO_A"

        self.nodes: dict[str, SimNode] = {}
        self.links: dict[str, SimLink] = {}
        self.workloads: dict[str, SimWorkload] = {}  # deployment_id -> workload
        self.events: list[SimEvent] = []

        self._round_robin_index: int = 0
        self._wall_time_last_tick: float = 0.0

    # ── Lifecycle ──────────────────────────────────────────────────────────

    def start(self):
        self.status = SimulationStatus.RUNNING
        self._wall_time_last_tick = time.monotonic()
        self._emit("simulation_started", {"tick": self.tick, "sim_time": self.sim_time})

    def pause(self):
        self.status = SimulationStatus.PAUSED
        self._emit("simulation_paused", {"tick": self.tick})

    def resume(self):
        self.status = SimulationStatus.RUNNING
        self._wall_time_last_tick = time.monotonic()
        self._emit("simulation_resumed", {"tick": self.tick})

    def reset(self, seed: Optional[int] = None):
        if seed is not None:
            self.seed = seed
        self.rng = random.Random(self.seed)
        self.sim_time = 0.0
        self.tick = 0
        self.status = SimulationStatus.IDLE
        self.events.clear()
        # Reset node resources and status
        for node in self.nodes.values():
            node.cpu_available = node.cpu_capacity
            node.memory_available = node.memory_capacity
            node.storage_available = node.storage_capacity
            node.battery_level = 100.0
            node.health_score = 1.0
            node.status = NodeStatus.ONLINE
        # Clear workloads
        self.workloads.clear()
        self._emit("simulation_reset", {"seed": self.seed})

    def step(self) -> list[SimEvent]:
        """Advance simulation by one tick. Returns events generated this tick."""
        if self.status not in (SimulationStatus.RUNNING, SimulationStatus.PAUSED):
            return []
        prev_event_count = len(self.events)
        self.sim_time += self.tick_duration
        self.tick += 1
        self._update_orbital_positions()
        self._update_link_availability()
        self._update_node_health()
        self._process_workloads()
        self._drain_completed_workloads()
        return self.events[prev_event_count:]

    # ── Node management ────────────────────────────────────────────────────

    def register_node(self, node: SimNode):
        self.nodes[node.id] = node
        self._emit("node_registered", {"node_id": node.id, "name": node.name})

    def fail_node(self, node_id: str):
        node = self.nodes.get(node_id)
        if not node:
            return
        node.status = NodeStatus.FAILED
        node.health_score = 0.0
        # Fail running workloads on this node
        for wl in self.workloads.values():
            if wl.assigned_node_id == node_id and wl.status == WorkloadStatus.RUNNING:
                self._release_node_resources(node, wl)
                wl.status = WorkloadStatus.FAILED
                wl.error_message = f"Node {node.name} failed"
                self._emit("workload_failed", {"deployment_id": wl.deployment_id, "reason": wl.error_message})
        self._emit("node_failed", {"node_id": node_id, "name": node.name})

    def restore_node(self, node_id: str):
        node = self.nodes.get(node_id)
        if not node:
            return
        node.status = NodeStatus.ONLINE
        node.health_score = 1.0
        node.battery_level = min(100.0, node.battery_level + 20.0)
        self._emit("node_restored", {"node_id": node_id, "name": node.name})

    def update_node_from_db(self, node_id: str, **kwargs):
        node = self.nodes.get(node_id)
        if node:
            for k, v in kwargs.items():
                if hasattr(node, k):
                    setattr(node, k, v)

    # ── Link management ────────────────────────────────────────────────────

    def register_link(self, link: SimLink):
        self.links[link.id] = link
        self._emit("link_registered", {"link_id": link.id})

    def update_link(self, link_id: str, **kwargs):
        link = self.links.get(link_id)
        if link:
            for k, v in kwargs.items():
                if hasattr(link, k):
                    setattr(link, k, v)
            self._emit("link_updated", {"link_id": link_id, "changes": kwargs})

    def partition_network(self, node_ids: list[str]):
        """Disable all links between partitioned nodes and the rest."""
        for link in self.links.values():
            src_in = link.source_id in node_ids
            tgt_in = link.target_id in node_ids
            if src_in != tgt_in:  # cross-partition link
                link.is_active = False
        self._emit("network_partitioned", {"isolated_nodes": node_ids})

    # ── Workload scheduling ────────────────────────────────────────────────

    def submit_workload(self, wl: SimWorkload):
        wl.queued_at = self.sim_time
        wl.status = WorkloadStatus.QUEUED
        self.workloads[wl.deployment_id] = wl
        self._emit("workload_queued", {"deployment_id": wl.deployment_id, "name": wl.name})

    def schedule_workload(self, deployment_id: str, policy: str) -> Optional[str]:
        """Schedule a queued workload. Returns assigned node_id or None."""
        wl = self.workloads.get(deployment_id)
        if not wl or wl.status != WorkloadStatus.QUEUED:
            return None
        node_id = self._select_node(wl, policy)
        if not node_id:
            wl.error_message = "No eligible node available"
            return None
        node = self.nodes[node_id]
        node.cpu_available -= wl.cpu_required
        node.memory_available -= wl.memory_required
        node.storage_available -= wl.storage_required
        wl.assigned_node_id = node_id
        wl.status = WorkloadStatus.RUNNING
        wl.started_at = self.sim_time
        self._emit("workload_scheduled", {
            "deployment_id": deployment_id,
            "node_id": node_id,
            "policy": policy,
            "rationale": wl.scheduling_rationale,
        })
        return node_id

    # ── Internal simulation steps ──────────────────────────────────────────

    def _update_orbital_positions(self):
        """Advance orbital phase for LEO satellites. Period ~90 min = 5400 sim-seconds."""
        for node in self.nodes.values():
            if node.node_type == "leo_satellite":
                node.orbital_phase = (node.orbital_phase + (self.tick_duration / 5400.0) * 360.0) % 360.0
                # Update lat/lon from simplified circular orbit
                node.latitude = math.sin(math.radians(node.orbital_phase * 2)) * 51.6  # ISS-like inclination
                node.longitude = (node.longitude + self.tick_duration * 0.0657) % 360.0 - 180.0

    def _update_link_availability(self):
        """Recompute link availability based on orbital geometry (simplified)."""
        for link in self.links.values():
            src = self.nodes.get(link.source_id)
            tgt = self.nodes.get(link.target_id)
            if not src or not tgt:
                continue
            if src.status == NodeStatus.FAILED or tgt.status == NodeStatus.FAILED:
                link.is_active = False
                continue
            # LEO-to-ground contact window: active when satellite is within ~60° elevation
            if src.node_type == "leo_satellite" or tgt.node_type == "leo_satellite":
                sat = src if src.node_type == "leo_satellite" else tgt
                gnd = tgt if src.node_type == "leo_satellite" else src
                angular_sep = abs(sat.orbital_phase % 180 - 90)  # simplified
                link.is_active = angular_sep < 60.0
            # Degraded nodes reduce link quality
            if src.status == NodeStatus.DEGRADED or tgt.status == NodeStatus.DEGRADED:
                link.packet_loss = min(0.3, link.packet_loss + 0.01)

    def _update_node_health(self):
        for node in self.nodes.values():
            if node.status == NodeStatus.FAILED:
                continue
            # Battery drain for satellites
            if node.node_type == "leo_satellite":
                cpu_util = 1.0 - (node.cpu_available / node.cpu_capacity) if node.cpu_capacity > 0 else 0
                drain = (0.05 + cpu_util * 0.1) * (self.tick_duration / 3600.0) * 100.0
                node.battery_level = max(0.0, node.battery_level - drain)
                if node.battery_level < 10.0 and node.status == NodeStatus.ONLINE:
                    node.status = NodeStatus.DEGRADED
                    self._emit("node_degraded", {"node_id": node.id, "battery": node.battery_level})
            # Temperature simulation
            cpu_util = 1.0 - (node.cpu_available / node.cpu_capacity) if node.cpu_capacity > 0 else 0
            node.temperature = 20.0 + cpu_util * 40.0 + self.rng.gauss(0, 1.0)
            # Health score
            node.health_score = min(1.0, (node.battery_level / 100.0) * 0.4 +
                                    (node.cpu_available / node.cpu_capacity) * 0.3 +
                                    (node.memory_available / node.memory_capacity) * 0.3)
            node.last_heartbeat = self.sim_time

    def _process_workloads(self):
        """Advance running workloads; check deadlines."""
        for wl in list(self.workloads.values()):
            if wl.status != WorkloadStatus.RUNNING:
                continue
            elapsed = self.sim_time - (wl.started_at if wl.started_at is not None else self.sim_time)
            # Check deadline
            if wl.deadline_seconds and (self.sim_time - wl.queued_at) > wl.deadline_seconds:
                self._fail_workload(wl, "Deadline exceeded")
                continue
            # Check node still available
            node = self.nodes.get(wl.assigned_node_id) if wl.assigned_node_id else None
            if node and node.status == NodeStatus.FAILED:
                self._fail_workload(wl, f"Node {node.name} failed during execution")
                continue
            # Simulate random transient failure (0.5% per tick)
            if self.rng.random() < 0.005:
                self._fail_workload(wl, "Transient execution error")

    def _drain_completed_workloads(self):
        """Mark workloads as completed when their expected duration has elapsed."""
        for wl in list(self.workloads.values()):
            if wl.status != WorkloadStatus.RUNNING:
                continue
            elapsed = self.sim_time - (wl.started_at if wl.started_at is not None else self.sim_time)
            if elapsed >= wl.expected_duration:
                node = self.nodes.get(wl.assigned_node_id) if wl.assigned_node_id else None
                if node:
                    self._release_node_resources(node, wl)
                wl.status = WorkloadStatus.COMPLETED
                wl.completed_at = self.sim_time
                wl.execution_duration_seconds = elapsed
                self._emit("workload_completed", {
                    "deployment_id": wl.deployment_id,
                    "node_id": wl.assigned_node_id,
                    "duration": elapsed,
                })

    def _fail_workload(self, wl: SimWorkload, reason: str):
        node = self.nodes.get(wl.assigned_node_id) if wl.assigned_node_id else None
        if node:
            self._release_node_resources(node, wl)
        if wl.retry_count < wl.retry_limit:
            wl.retry_count += 1
            wl.status = WorkloadStatus.RETRYING
            wl.assigned_node_id = None
            wl.started_at = None
            self._emit("workload_retrying", {"deployment_id": wl.deployment_id, "attempt": wl.retry_count})
            # Re-queue for next tick
            wl.status = WorkloadStatus.QUEUED
        else:
            wl.status = WorkloadStatus.FAILED
            wl.error_message = reason
            self._emit("workload_failed", {"deployment_id": wl.deployment_id, "reason": reason})

    def _release_node_resources(self, node: SimNode, wl: SimWorkload):
        node.cpu_available = min(node.cpu_capacity, node.cpu_available + wl.cpu_required)
        node.memory_available = min(node.memory_capacity, node.memory_available + wl.memory_required)
        node.storage_available = min(node.storage_capacity, node.storage_available + wl.storage_required)

    def _select_node(self, wl: SimWorkload, policy: str) -> Optional[str]:
        eligible = [
            n for n in self.nodes.values()
            if n.status == NodeStatus.ONLINE
            and n.cpu_available >= wl.cpu_required
            and n.memory_available >= wl.memory_required
            and n.storage_available >= wl.storage_required
        ]
        if not eligible:
            wl.scheduling_rationale = "No eligible nodes — insufficient resources or all offline"
            return None

        if policy == "round_robin":
            node = eligible[self._round_robin_index % len(eligible)]
            self._round_robin_index += 1
            wl.scheduling_rationale = f"Round-robin selection: {node.name}"

        elif policy == "least_loaded":
            node = max(eligible, key=lambda n: n.cpu_available / n.cpu_capacity)
            wl.scheduling_rationale = f"Least-loaded: {node.name} ({node.cpu_available:.1f}/{node.cpu_capacity:.1f} CPU free)"

        elif policy == "resource_aware":
            def score(n):
                cpu_score = n.cpu_available / n.cpu_capacity
                mem_score = n.memory_available / n.memory_capacity
                return 0.6 * cpu_score + 0.4 * mem_score
            node = max(eligible, key=score)
            wl.scheduling_rationale = f"Resource-aware: {node.name} (score={score(node):.2f})"

        elif policy == "latency_aware":
            def latency_score(n):
                links = [l for l in self.links.values()
                         if (l.source_id == n.id or l.target_id == n.id) and l.is_active]
                if not links:
                    return float("inf")
                return sum(l.base_latency_ms for l in links) / len(links)
            node = min(eligible, key=latency_score)
            wl.scheduling_rationale = f"Latency-aware: {node.name} (avg latency={latency_score(node):.1f}ms)"

        elif policy == "deadline_aware":
            if wl.deadline_seconds:
                remaining = wl.deadline_seconds - (self.sim_time - wl.queued_at)
                # Prefer fastest node (most CPU available)
                node = max(eligible, key=lambda n: n.cpu_available)
                wl.scheduling_rationale = f"Deadline-aware: {node.name} ({remaining:.0f}s remaining)"
            else:
                node = eligible[0]
                wl.scheduling_rationale = f"Deadline-aware (no deadline): {node.name}"

        elif policy == "semantic_aware":
            # High-importance workloads get best-resourced nodes
            if wl.semantic_importance > 0.7:
                node = max(eligible, key=lambda n: n.health_score)
                wl.scheduling_rationale = f"Semantic-aware (high importance={wl.semantic_importance:.2f}): best node {node.name}"
            else:
                node = max(eligible, key=lambda n: n.cpu_available / n.cpu_capacity)
                wl.scheduling_rationale = f"Semantic-aware (routine importance={wl.semantic_importance:.2f}): {node.name}"

        else:
            node = eligible[0]
            wl.scheduling_rationale = f"Default: {node.name}"

        return node.id

    # ── Metrics snapshot ───────────────────────────────────────────────────

    def get_metrics(self) -> dict:
        nodes = list(self.nodes.values())
        online = [n for n in nodes if n.status == NodeStatus.ONLINE]
        offline = [n for n in nodes if n.status == NodeStatus.OFFLINE]
        degraded = [n for n in nodes if n.status == NodeStatus.DEGRADED]
        failed = [n for n in nodes if n.status == NodeStatus.FAILED]

        active_links = [l for l in self.links.values() if l.is_active]
        wls = list(self.workloads.values())

        avg_latency = (sum(l.base_latency_ms for l in active_links) / len(active_links)) if active_links else 0.0
        avg_packet_loss = (sum(l.packet_loss for l in active_links) / len(active_links)) if active_links else 0.0
        total_bw = sum(l.bandwidth_mbps for l in active_links)

        cpu_util = 0.0
        mem_util = 0.0
        if online:
            cpu_util = sum((1 - n.cpu_available / n.cpu_capacity) for n in online) / len(online)
            mem_util = sum((1 - n.memory_available / n.memory_capacity) for n in online) / len(online)

        return {
            "sim_time": self.sim_time,
            "tick": self.tick,
            "status": self.status.value,
            "nodes_total": len(nodes),
            "nodes_online": len(online),
            "nodes_offline": len(offline),
            "nodes_degraded": len(degraded),
            "nodes_failed": len(failed),
            "links_active": len(active_links),
            "links_total": len(self.links),
            "workloads_running": len([w for w in wls if w.status == WorkloadStatus.RUNNING]),
            "workloads_pending": len([w for w in wls if w.status in (WorkloadStatus.QUEUED, WorkloadStatus.SCHEDULED)]),
            "workloads_completed": len([w for w in wls if w.status == WorkloadStatus.COMPLETED]),
            "workloads_failed": len([w for w in wls if w.status == WorkloadStatus.FAILED]),
            "avg_latency_ms": round(avg_latency, 2),
            "avg_packet_loss": round(avg_packet_loss, 4),
            "total_bandwidth_mbps": round(total_bw, 2),
            "cpu_utilization": round(cpu_util, 4),
            "memory_utilization": round(mem_util, 4),
        }

    def get_topology(self) -> dict:
        return {
            "nodes": [
                {
                    "id": n.id,
                    "name": n.name,
                    "type": n.node_type,
                    "status": n.status.value,
                    "health_score": n.health_score,
                    "latitude": n.latitude,
                    "longitude": n.longitude,
                    "altitude_km": n.altitude_km,
                    "orbital_phase": n.orbital_phase,
                    "cpu_available": n.cpu_available,
                    "cpu_capacity": n.cpu_capacity,
                    "memory_available": n.memory_available,
                    "memory_capacity": n.memory_capacity,
                    "battery_level": n.battery_level,
                    "temperature": n.temperature,
                }
                for n in self.nodes.values()
            ],
            "links": [
                {
                    "id": l.id,
                    "source": l.source_id,
                    "target": l.target_id,
                    "latency_ms": l.base_latency_ms,
                    "bandwidth_mbps": l.bandwidth_mbps,
                    "packet_loss": l.packet_loss,
                    "is_active": l.is_active,
                }
                for l in self.links.values()
            ],
        }

    def _emit(self, event_type: str, detail: dict):
        self.events.append(SimEvent(sim_time=self.sim_time, event_type=event_type, detail=detail))


# Singleton engine instance shared across the application
_engine: Optional[SimulationEngine] = None


def get_engine() -> SimulationEngine:
    global _engine
    if _engine is None:
        _engine = SimulationEngine()
    return _engine

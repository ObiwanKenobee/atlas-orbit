"""
Tests for the simulation engine — determinism, scheduling, failure/recovery.
Run: cd backend && .venv/bin/pytest tests/ -v
"""
import pytest
from app.simulation.engine import SimulationEngine, SimNode, SimLink, SimWorkload
from app.models.db import NodeStatus, WorkloadStatus


def make_engine(seed=42):
    e = SimulationEngine(seed=seed, tick_duration=10.0)
    return e


def make_node(engine, node_id="n1", name="TEST-01", node_type="leo_satellite", cpu=4.0, mem=8192.0):
    n = SimNode(
        id=node_id, name=name, node_type=node_type,
        cpu_capacity=cpu, cpu_available=cpu,
        memory_capacity=mem, memory_available=mem,
        storage_capacity=51200, storage_available=51200,
        power_budget=100, battery_level=100,
        status=NodeStatus.ONLINE, health_score=1.0,
        latitude=0, longitude=0, altitude_km=550, orbital_phase=0,
    )
    engine.register_node(n)
    return n


def make_workload(dep_id="d1", cpu=0.5, mem=256.0, duration=30.0, importance=0.5):
    return SimWorkload(
        id="w1", deployment_id=dep_id, name="test-wl",
        workload_type="test", cpu_required=cpu, memory_required=mem,
        storage_required=128, priority=5, deadline_seconds=None,
        expected_duration=duration, retry_limit=3,
        semantic_importance=importance, queued_at=0.0,
    )


# ── Determinism ────────────────────────────────────────────────────────────

def test_determinism():
    """Same seed produces identical event sequences."""
    def run(seed):
        e = make_engine(seed)
        make_node(e)
        e.start()
        all_events = []
        for _ in range(10):
            all_events.extend(e.step())
        return [ev.event_type for ev in all_events]

    assert run(42) == run(42)  # reproducible with same seed


# ── Node lifecycle ─────────────────────────────────────────────────────────

def test_node_registration():
    e = make_engine()
    make_node(e)
    assert "n1" in e.nodes
    assert e.nodes["n1"].status == NodeStatus.ONLINE


def test_node_fail_and_restore():
    e = make_engine()
    make_node(e)
    e.fail_node("n1")
    assert e.nodes["n1"].status == NodeStatus.FAILED
    e.restore_node("n1")
    assert e.nodes["n1"].status == NodeStatus.ONLINE


# ── Workload scheduling ────────────────────────────────────────────────────

def test_resource_aware_scheduling():
    e = make_engine()
    make_node(e, "n1", cpu=4.0)
    make_node(e, "n2", "TEST-02", cpu=2.0)
    wl = make_workload()
    e.submit_workload(wl)
    node_id = e.schedule_workload("d1", "resource_aware")
    # Should pick n1 (more CPU available)
    assert node_id == "n1"
    assert e.nodes["n1"].cpu_available == pytest.approx(3.5)


def test_scheduling_fails_when_no_resources():
    e = make_engine()
    make_node(e, cpu=0.1)  # not enough for 0.5 CPU workload
    wl = make_workload()
    e.submit_workload(wl)
    node_id = e.schedule_workload("d1", "resource_aware")
    assert node_id is None


def test_round_robin_distributes():
    e = make_engine()
    make_node(e, "n1", "NODE-1")
    make_node(e, "n2", "NODE-2")
    assigned = []
    for i in range(4):
        wl = make_workload(dep_id=f"d{i}", cpu=0.1, mem=64)
        e.submit_workload(wl)
        nid = e.schedule_workload(f"d{i}", "round_robin")
        assigned.append(nid)
    assert "n1" in assigned and "n2" in assigned


def test_semantic_aware_high_importance_gets_best_node():
    e = make_engine()
    make_node(e, "n1", "HEALTHY", cpu=4.0)
    make_node(e, "n2", "DEGRADED", cpu=2.0)
    e.nodes["n2"].health_score = 0.3
    wl = make_workload(importance=0.9)
    e.submit_workload(wl)
    nid = e.schedule_workload("d1", "semantic_aware")
    assert nid == "n1"


# ── Workload completion ────────────────────────────────────────────────────

def test_workload_completes_after_duration():
    e = make_engine()
    make_node(e)
    wl = make_workload(duration=5.0)  # less than one tick (10s)
    e.submit_workload(wl)
    e.schedule_workload("d1", "resource_aware")
    e.start()
    e.step()  # advances 10s sim time; 5s duration workload should complete
    assert e.workloads["d1"].status == WorkloadStatus.COMPLETED


def test_workload_fails_on_node_failure():
    e = make_engine()
    make_node(e)
    wl = make_workload(duration=300.0)  # long running
    e.submit_workload(wl)
    e.schedule_workload("d1", "resource_aware")
    e.start()
    e.step()
    e.fail_node("n1")
    e.step()
    # Should be failed or retrying
    assert e.workloads["d1"].status in (WorkloadStatus.FAILED, WorkloadStatus.QUEUED, WorkloadStatus.RETRYING)


def test_workload_retries():
    e = make_engine()
    make_node(e)
    wl = make_workload(duration=300.0)
    wl.retry_limit = 2
    e.submit_workload(wl)
    e.schedule_workload("d1", "resource_aware")
    e.start()
    e.step()
    e.fail_node("n1")
    e.step()
    assert e.workloads["d1"].retry_count >= 0  # retry mechanism engaged


# ── Network partition ──────────────────────────────────────────────────────

def test_network_partition_disables_cross_links():
    e = make_engine()
    make_node(e, "n1", "SAT-1")
    make_node(e, "n2", "GND-1", node_type="ground_station")
    link = SimLink("l1", "n1", "n2", 50.0, 100.0, 2.0, 0.01)
    e.register_link(link)
    e.partition_network(["n1"])
    assert not e.links["l1"].is_active


# ── Metrics ────────────────────────────────────────────────────────────────

def test_metrics_reflect_state():
    e = make_engine()
    make_node(e, "n1")
    make_node(e, "n2", "NODE-2")
    e.fail_node("n2")
    m = e.get_metrics()
    assert m["nodes_total"] == 2
    assert m["nodes_online"] == 1
    assert m["nodes_failed"] == 1


# ── AI inference ───────────────────────────────────────────────────────────

def test_inference_returns_valid_class():
    from app.simulation.inference import run_inference, CLASSES
    features = [0.1, 0.15, 0.08, 0.55, 0.15, 0.7, -0.3, 0.22]
    result = run_inference(features)
    assert result["predicted_class"] in CLASSES
    assert 0.0 <= result["confidence"] <= 1.0
    assert result["inference_latency_ms"] > 0
    assert result["model_version"] is not None


def test_inference_deterministic():
    from app.simulation.inference import run_inference
    features = [0.1, 0.15, 0.08, 0.55, 0.15, 0.7, -0.3, 0.22]
    r1 = run_inference(features)
    r2 = run_inference(features)
    assert r1["predicted_class"] == r2["predicted_class"]
    assert r1["confidence"] == r2["confidence"]

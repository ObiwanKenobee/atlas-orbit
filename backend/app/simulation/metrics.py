from prometheus_client import Gauge, Counter, Histogram, CollectorRegistry, generate_latest, CONTENT_TYPE_LATEST

registry = CollectorRegistry()

nodes_total = Gauge("atlas_nodes_total", "Total simulated nodes", registry=registry)
nodes_online = Gauge("atlas_nodes_online", "Online nodes", registry=registry)
nodes_degraded = Gauge("atlas_nodes_degraded", "Degraded nodes", registry=registry)
nodes_failed = Gauge("atlas_nodes_failed", "Failed nodes", registry=registry)

node_cpu_utilization = Gauge("atlas_node_cpu_utilization", "CPU utilization per node", ["node_id", "node_name"], registry=registry)
node_memory_utilization = Gauge("atlas_node_memory_utilization", "Memory utilization per node", ["node_id", "node_name"], registry=registry)
node_battery_level = Gauge("atlas_node_battery_level", "Battery level per node", ["node_id", "node_name"], registry=registry)

network_latency_ms = Gauge("atlas_network_latency_ms", "Average network latency ms", registry=registry)
network_packet_loss = Gauge("atlas_network_packet_loss_ratio", "Average packet loss ratio", registry=registry)
network_bandwidth_mbps = Gauge("atlas_network_bandwidth_mbps", "Total active bandwidth Mbps", registry=registry)

workloads_running = Gauge("atlas_workloads_running", "Running workloads", registry=registry)
workloads_pending = Gauge("atlas_workloads_pending", "Pending workloads", registry=registry)
workloads_failed = Gauge("atlas_workloads_failed", "Failed workloads", registry=registry)
workloads_completed = Counter("atlas_workloads_completed_total", "Total completed workloads", registry=registry)

inference_requests = Counter("atlas_inference_requests_total", "Total inference requests", ["node_id"], registry=registry)
inference_latency = Histogram("atlas_inference_latency_ms", "Inference latency ms", ["node_id"],
                               buckets=[1, 5, 10, 25, 50, 100, 250, 500], registry=registry)

sim_tick = Gauge("atlas_simulation_tick", "Current simulation tick", registry=registry)
sim_time = Gauge("atlas_simulation_time_seconds", "Current simulation time seconds", registry=registry)


def update_from_engine(engine):
    m = engine.get_metrics()
    nodes_total.set(m["nodes_total"])
    nodes_online.set(m["nodes_online"])
    nodes_degraded.set(m["nodes_degraded"])
    nodes_failed.set(m["nodes_failed"])
    network_latency_ms.set(m["avg_latency_ms"])
    network_packet_loss.set(m["avg_packet_loss"])
    network_bandwidth_mbps.set(m["total_bandwidth_mbps"])
    workloads_running.set(m["workloads_running"])
    workloads_pending.set(m["workloads_pending"])
    workloads_failed.set(m["workloads_failed"])
    sim_tick.set(m["tick"])
    sim_time.set(m["sim_time"])

    for node in engine.nodes.values():
        cpu_util = 1.0 - (node.cpu_available / node.cpu_capacity) if node.cpu_capacity > 0 else 0
        mem_util = 1.0 - (node.memory_available / node.memory_capacity) if node.memory_capacity > 0 else 0
        node_cpu_utilization.labels(node_id=node.id, node_name=node.name).set(cpu_util)
        node_memory_utilization.labels(node_id=node.id, node_name=node.name).set(mem_util)
        node_battery_level.labels(node_id=node.id, node_name=node.name).set(node.battery_level)

"""
Seed the database and simulation engine with MISSION 001 initial state.
Creates 3 LEO satellites, 2 ground stations, 1 edge gateway, 1 cloud node,
and the communication links between them.
"""
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.db import Node, NodeType, NodeStatus, NetworkLink, User, UserRole, Operator, SimulationState, SimulationStatus
from app.core.security import hash_password
from app.simulation.engine import get_engine, SimNode, SimLink


def _db_node_to_sim(node: Node) -> SimNode:
    return SimNode(
        id=node.id, name=node.name, node_type=node.node_type.value,
        cpu_capacity=node.cpu_capacity, cpu_available=node.cpu_available,
        memory_capacity=node.memory_capacity, memory_available=node.memory_available,
        storage_capacity=node.storage_capacity, storage_available=node.storage_available,
        power_budget=node.power_budget, battery_level=node.battery_level,
        status=node.status, health_score=node.health_score,
        latitude=node.latitude, longitude=node.longitude,
        altitude_km=node.altitude_km, orbital_phase=node.orbital_phase,
    )


SEED_NODES = [
    {"name": "LEO-ALPHA", "type": NodeType.LEO_SATELLITE, "cpu": 4.0, "mem": 8192, "lat": 51.6, "lon": -30.0, "alt": 550, "phase": 0.0},
    {"name": "LEO-BETA",  "type": NodeType.LEO_SATELLITE, "cpu": 4.0, "mem": 8192, "lat": 51.6, "lon": 90.0,  "alt": 550, "phase": 120.0},
    {"name": "LEO-GAMMA", "type": NodeType.LEO_SATELLITE, "cpu": 4.0, "mem": 8192, "lat": 51.6, "lon": 210.0, "alt": 550, "phase": 240.0},
    {"name": "GND-HOUSTON",  "type": NodeType.GROUND_STATION, "cpu": 16.0, "mem": 32768, "lat": 29.7, "lon": -95.4, "alt": 0, "phase": 0.0},
    {"name": "GND-MADRID",   "type": NodeType.GROUND_STATION, "cpu": 16.0, "mem": 32768, "lat": 40.4, "lon": -3.7,  "alt": 0, "phase": 0.0},
    {"name": "EDGE-GW-01",   "type": NodeType.EDGE_GATEWAY,   "cpu": 8.0,  "mem": 16384, "lat": 37.8, "lon": -122.4, "alt": 0, "phase": 0.0},
    {"name": "CLOUD-CORE-01","type": NodeType.CLOUD_NODE,     "cpu": 64.0, "mem": 131072,"lat": 39.0, "lon": -77.0,  "alt": 0, "phase": 0.0},
]

# Links: (source_name, target_name, latency_ms, bandwidth_mbps, jitter_ms, packet_loss)
SEED_LINKS = [
    ("LEO-ALPHA",  "GND-HOUSTON",  280.0, 50.0,  5.0, 0.02),
    ("LEO-ALPHA",  "GND-MADRID",   290.0, 50.0,  5.0, 0.02),
    ("LEO-BETA",   "GND-HOUSTON",  285.0, 50.0,  5.0, 0.02),
    ("LEO-BETA",   "GND-MADRID",   275.0, 50.0,  5.0, 0.02),
    ("LEO-GAMMA",  "GND-HOUSTON",  295.0, 50.0,  6.0, 0.03),
    ("LEO-GAMMA",  "GND-MADRID",   280.0, 50.0,  6.0, 0.03),
    ("LEO-ALPHA",  "LEO-BETA",     10.0,  200.0, 1.0, 0.001),
    ("LEO-BETA",   "LEO-GAMMA",    10.0,  200.0, 1.0, 0.001),
    ("GND-HOUSTON","EDGE-GW-01",   20.0,  1000.0,1.0, 0.001),
    ("GND-MADRID", "EDGE-GW-01",   80.0,  500.0, 2.0, 0.001),
    ("EDGE-GW-01", "CLOUD-CORE-01",15.0,  10000.0,0.5,0.0001),
    ("GND-HOUSTON","CLOUD-CORE-01",10.0,  10000.0,0.5,0.0001),
]


async def seed_database(db: AsyncSession):
    # Check if already seeded
    result = await db.execute(select(Node).limit(1))
    existing_node = result.scalar_one_or_none()
    
    engine = get_engine()
    
    if existing_node:
        # DB already seeded — reload all nodes and links into the engine
        all_nodes = (await db.execute(select(Node))).scalars().all()
        for node in all_nodes:
            if node.id not in engine.nodes:
                engine.register_node(_db_node_to_sim(node))
        all_links = (await db.execute(select(NetworkLink))).scalars().all()
        for link in all_links:
            if link.id not in engine.links:
                engine.register_link(SimLink(
                    id=link.id, source_id=link.source_node_id, target_id=link.target_node_id,
                    base_latency_ms=link.latency_ms, bandwidth_mbps=link.bandwidth_mbps,
                    jitter_ms=link.jitter_ms, packet_loss=link.packet_loss,
                ))
        return

    # Default operator
    operator = Operator(id=str(uuid.uuid4()), name="Atlas Primary", description="Default simulation operator")
    db.add(operator)

    # Default admin user
    admin = User(
        id=str(uuid.uuid4()),
        username="admin",
        email="admin@atlas-orbit.sim",
        hashed_password=hash_password("atlas-admin-2024"),
        role=UserRole.ADMIN,
    )
    observer = User(
        id=str(uuid.uuid4()),
        username="observer",
        email="observer@atlas-orbit.sim",
        hashed_password=hash_password("atlas-observer-2024"),
        role=UserRole.OBSERVER,
    )
    db.add(admin)
    db.add(observer)

    # Simulation state
    sim_state = SimulationState(id=1, status=SimulationStatus.IDLE, tick=0, sim_time_seconds=0.0)
    db.add(sim_state)

    await db.flush()

    # Create nodes
    node_map: dict[str, Node] = {}
    engine = get_engine()
    for nd in SEED_NODES:
        node = Node(
            id=str(uuid.uuid4()),
            name=nd["name"],
            node_type=nd["type"],
            operator_id=operator.id,
            cpu_capacity=nd["cpu"],
            cpu_available=nd["cpu"],
            memory_capacity=nd["mem"],
            memory_available=nd["mem"],
            storage_capacity=51200.0,
            storage_available=51200.0,
            power_budget=100.0,
            battery_level=100.0,
            status=NodeStatus.ONLINE,
            health_score=1.0,
            latitude=nd["lat"],
            longitude=nd["lon"],
            altitude_km=nd["alt"],
            orbital_phase=nd["phase"],
        )
        db.add(node)
        node_map[nd["name"]] = node
        engine.register_node(_db_node_to_sim(node))

    await db.flush()

    # Create links
    for src_name, tgt_name, lat, bw, jit, pl in SEED_LINKS:
        src = node_map[src_name]
        tgt = node_map[tgt_name]
        link = NetworkLink(
            id=str(uuid.uuid4()),
            source_node_id=src.id,
            target_node_id=tgt.id,
            latency_ms=lat,
            bandwidth_mbps=bw,
            jitter_ms=jit,
            packet_loss=pl,
            is_active=True,
        )
        db.add(link)
        engine.register_link(SimLink(
            id=link.id,
            source_id=src.id,
            target_id=tgt.id,
            base_latency_ms=lat,
            bandwidth_mbps=bw,
            jitter_ms=jit,
            packet_loss=pl,
        ))

    await db.commit()

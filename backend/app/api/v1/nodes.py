from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.db import Node, NodeType, NodeStatus, UserRole
from app.simulation.engine import get_engine, SimNode
import uuid

router = APIRouter(prefix="/nodes", tags=["nodes"])


class NodeCreate(BaseModel):
    name: str
    node_type: NodeType
    operator_id: Optional[str] = None
    cpu_capacity: float = 4.0
    memory_capacity: float = 8192.0
    storage_capacity: float = 51200.0
    power_budget: float = 100.0
    latitude: float = 0.0
    longitude: float = 0.0
    altitude_km: float = 550.0
    orbital_phase: float = 0.0


class NodeUpdate(BaseModel):
    status: Optional[NodeStatus] = None
    cpu_capacity: Optional[float] = None
    memory_capacity: Optional[float] = None


def _db_to_sim(node: Node) -> SimNode:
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


@router.get("")
async def list_nodes(db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(Node))
    nodes = result.scalars().all()
    engine = get_engine()
    out = []
    for n in nodes:
        sim = engine.nodes.get(n.id)
        d = {
            "id": n.id, "name": n.name, "node_type": n.node_type,
            "status": sim.status.value if sim else n.status.value,
            "cpu_capacity": n.cpu_capacity,
            "cpu_available": sim.cpu_available if sim else n.cpu_available,
            "memory_capacity": n.memory_capacity,
            "memory_available": sim.memory_available if sim else n.memory_available,
            "storage_capacity": n.storage_capacity,
            "storage_available": sim.storage_available if sim else n.storage_available,
            "battery_level": sim.battery_level if sim else n.battery_level,
            "health_score": sim.health_score if sim else n.health_score,
            "temperature": sim.temperature if sim else n.temperature,
            "latitude": sim.latitude if sim else n.latitude,
            "longitude": sim.longitude if sim else n.longitude,
            "altitude_km": n.altitude_km,
            "orbital_phase": sim.orbital_phase if sim else n.orbital_phase,
            "operator_id": n.operator_id,
            "created_at": n.created_at.isoformat(),
        }
        out.append(d)
    return out


@router.post("", status_code=201)
async def create_node(
    data: NodeCreate,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR)),
):
    node = Node(
        id=str(uuid.uuid4()),
        name=data.name,
        node_type=data.node_type,
        operator_id=data.operator_id,
        cpu_capacity=data.cpu_capacity,
        cpu_available=data.cpu_capacity,
        memory_capacity=data.memory_capacity,
        memory_available=data.memory_capacity,
        storage_capacity=data.storage_capacity,
        storage_available=data.storage_capacity,
        power_budget=data.power_budget,
        battery_level=100.0,
        status=NodeStatus.ONLINE,
        health_score=1.0,
        latitude=data.latitude,
        longitude=data.longitude,
        altitude_km=data.altitude_km,
        orbital_phase=data.orbital_phase,
    )
    db.add(node)
    await db.commit()
    await db.refresh(node)
    get_engine().register_node(_db_to_sim(node))
    return node


@router.get("/{node_id}")
async def get_node(node_id: str, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(Node).where(Node.id == node_id))
    node = result.scalar_one_or_none()
    if not node:
        raise HTTPException(404, "Node not found")
    sim = get_engine().nodes.get(node_id)
    return {
        "id": node.id, "name": node.name, "node_type": node.node_type,
        "status": sim.status.value if sim else node.status.value,
        "cpu_capacity": node.cpu_capacity,
        "cpu_available": sim.cpu_available if sim else node.cpu_available,
        "memory_capacity": node.memory_capacity,
        "memory_available": sim.memory_available if sim else node.memory_available,
        "battery_level": sim.battery_level if sim else node.battery_level,
        "health_score": sim.health_score if sim else node.health_score,
        "temperature": sim.temperature if sim else node.temperature,
        "latitude": sim.latitude if sim else node.latitude,
        "longitude": sim.longitude if sim else node.longitude,
        "orbital_phase": sim.orbital_phase if sim else node.orbital_phase,
        "altitude_km": node.altitude_km,
        "operator_id": node.operator_id,
    }


@router.post("/{node_id}/fail")
async def fail_node(node_id: str, db: AsyncSession = Depends(get_db), _=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR))):
    result = await db.execute(select(Node).where(Node.id == node_id))
    node = result.scalar_one_or_none()
    if not node:
        raise HTTPException(404, "Node not found")
    get_engine().fail_node(node_id)
    node.status = NodeStatus.FAILED
    await db.commit()
    return {"status": "failed", "node_id": node_id}


@router.post("/{node_id}/restore")
async def restore_node(node_id: str, db: AsyncSession = Depends(get_db), _=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR))):
    result = await db.execute(select(Node).where(Node.id == node_id))
    node = result.scalar_one_or_none()
    if not node:
        raise HTTPException(404, "Node not found")
    get_engine().restore_node(node_id)
    node.status = NodeStatus.ONLINE
    await db.commit()
    return {"status": "restored", "node_id": node_id}


@router.post("/{node_id}/restart")
async def restart_node(node_id: str, db: AsyncSession = Depends(get_db), _=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR))):
    result = await db.execute(select(Node).where(Node.id == node_id))
    node = result.scalar_one_or_none()
    if not node:
        raise HTTPException(404, "Node not found")
    get_engine().fail_node(node_id)
    get_engine().restore_node(node_id)
    node.status = NodeStatus.ONLINE
    await db.commit()
    return {"status": "restarted", "node_id": node_id}

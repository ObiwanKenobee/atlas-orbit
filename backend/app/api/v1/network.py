from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.db import NetworkLink, UserRole
from app.simulation.engine import get_engine, SimLink
import uuid

router = APIRouter(prefix="/network", tags=["network"])


class LinkCreate(BaseModel):
    source_node_id: str
    target_node_id: str
    latency_ms: float = 50.0
    bandwidth_mbps: float = 100.0
    jitter_ms: float = 2.0
    packet_loss: float = 0.0


class LinkUpdate(BaseModel):
    latency_ms: Optional[float] = None
    bandwidth_mbps: Optional[float] = None
    jitter_ms: Optional[float] = None
    packet_loss: Optional[float] = None
    is_active: Optional[bool] = None


class PartitionRequest(BaseModel):
    node_ids: List[str]


@router.get("/topology")
async def get_topology(_=Depends(get_current_user)):
    return get_engine().get_topology()


@router.get("/links")
async def list_links(db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(NetworkLink))
    links = result.scalars().all()
    engine = get_engine()
    out = []
    for l in links:
        sim = engine.links.get(l.id)
        out.append({
            "id": l.id,
            "source_node_id": l.source_node_id,
            "target_node_id": l.target_node_id,
            "latency_ms": sim.base_latency_ms if sim else l.latency_ms,
            "bandwidth_mbps": sim.bandwidth_mbps if sim else l.bandwidth_mbps,
            "jitter_ms": sim.jitter_ms if sim else l.jitter_ms,
            "packet_loss": sim.packet_loss if sim else l.packet_loss,
            "is_active": sim.is_active if sim else l.is_active,
        })
    return out


@router.post("/links", status_code=201)
async def create_link(
    data: LinkCreate,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR)),
):
    link = NetworkLink(
        id=str(uuid.uuid4()),
        source_node_id=data.source_node_id,
        target_node_id=data.target_node_id,
        latency_ms=data.latency_ms,
        bandwidth_mbps=data.bandwidth_mbps,
        jitter_ms=data.jitter_ms,
        packet_loss=data.packet_loss,
    )
    db.add(link)
    await db.commit()
    await db.refresh(link)
    get_engine().register_link(SimLink(
        id=link.id,
        source_id=link.source_node_id,
        target_id=link.target_node_id,
        base_latency_ms=link.latency_ms,
        bandwidth_mbps=link.bandwidth_mbps,
        jitter_ms=link.jitter_ms,
        packet_loss=link.packet_loss,
    ))
    return link


@router.patch("/links/{link_id}")
async def update_link(
    link_id: str,
    data: LinkUpdate,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR)),
):
    result = await db.execute(select(NetworkLink).where(NetworkLink.id == link_id))
    link = result.scalar_one_or_none()
    if not link:
        raise HTTPException(404, "Link not found")
    updates = data.model_dump(exclude_none=True)
    for k, v in updates.items():
        setattr(link, k, v)
    await db.commit()
    # Sync to engine
    engine_updates = {}
    if data.latency_ms is not None:
        engine_updates["base_latency_ms"] = data.latency_ms
    if data.bandwidth_mbps is not None:
        engine_updates["bandwidth_mbps"] = data.bandwidth_mbps
    if data.jitter_ms is not None:
        engine_updates["jitter_ms"] = data.jitter_ms
    if data.packet_loss is not None:
        engine_updates["packet_loss"] = data.packet_loss
    if data.is_active is not None:
        engine_updates["is_active"] = data.is_active
    get_engine().update_link(link_id, **engine_updates)
    return {"status": "updated", "link_id": link_id}


@router.post("/partitions")
async def partition_network(
    req: PartitionRequest,
    _=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR)),
):
    get_engine().partition_network(req.node_ids)
    return {"status": "partitioned", "isolated_nodes": req.node_ids}

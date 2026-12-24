from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.db import Workload, WorkloadDeployment, WorkloadStatus, SchedulingPolicy, UserRole
from app.simulation.engine import get_engine, SimWorkload
import uuid

router = APIRouter(prefix="/workloads", tags=["workloads"])

WORKLOAD_CATALOGUE = [
    {"type": "ai_inference", "cpu": 1.0, "memory": 512.0, "storage": 256.0, "duration": 15.0},
    {"type": "earth_obs_classification", "cpu": 0.5, "memory": 256.0, "storage": 128.0, "duration": 10.0},
    {"type": "image_preprocessing", "cpu": 0.5, "memory": 512.0, "storage": 1024.0, "duration": 20.0},
    {"type": "data_compression", "cpu": 0.25, "memory": 128.0, "storage": 512.0, "duration": 8.0},
    {"type": "telemetry_analysis", "cpu": 0.25, "memory": 128.0, "storage": 64.0, "duration": 5.0},
    {"type": "data_relay", "cpu": 0.1, "memory": 64.0, "storage": 256.0, "duration": 3.0},
    {"type": "network_monitoring", "cpu": 0.1, "memory": 64.0, "storage": 32.0, "duration": 60.0},
    {"type": "distributed_computation", "cpu": 2.0, "memory": 1024.0, "storage": 512.0, "duration": 45.0},
]


class WorkloadCreate(BaseModel):
    name: str
    workload_type: str
    cpu_required: float = 0.5
    memory_required: float = 256.0
    storage_required: float = 512.0
    priority: int = 5
    deadline_seconds: Optional[float] = None
    expected_duration_seconds: float = 30.0
    retry_limit: int = 3
    semantic_importance: float = 0.5
    scheduling_policy: SchedulingPolicy = SchedulingPolicy.RESOURCE_AWARE


@router.get("/catalogue")
async def get_catalogue(_=Depends(get_current_user)):
    return WORKLOAD_CATALOGUE


@router.get("")
async def list_workloads(db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(WorkloadDeployment))
    deployments = result.scalars().all()
    engine = get_engine()
    out = []
    for dep in deployments:
        sim = engine.workloads.get(dep.id)
        out.append({
            "deployment_id": dep.id,
            "workload_id": dep.workload_id,
            "node_id": dep.node_id,
            "status": sim.status.value if sim else dep.status.value,
            "scheduling_policy": dep.scheduling_policy,
            "scheduling_rationale": sim.scheduling_rationale if sim else dep.scheduling_rationale,
            "retry_count": sim.retry_count if sim else dep.retry_count,
            "queued_at": dep.queued_at.isoformat(),
            "started_at": dep.started_at.isoformat() if dep.started_at else None,
            "completed_at": dep.completed_at.isoformat() if dep.completed_at else None,
            "error_message": sim.error_message if sim else dep.error_message,
        })
    return out


@router.post("", status_code=201)
async def create_workload(
    data: WorkloadCreate,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR)),
):
    wl = Workload(
        id=str(uuid.uuid4()),
        name=data.name,
        workload_type=data.workload_type,
        cpu_required=data.cpu_required,
        memory_required=data.memory_required,
        storage_required=data.storage_required,
        priority=data.priority,
        deadline_seconds=data.deadline_seconds,
        expected_duration_seconds=data.expected_duration_seconds,
        retry_limit=data.retry_limit,
        semantic_importance=data.semantic_importance,
    )
    dep = WorkloadDeployment(
        id=str(uuid.uuid4()),
        workload_id=wl.id,
        status=WorkloadStatus.QUEUED,
        scheduling_policy=data.scheduling_policy,
    )
    db.add(wl)
    db.add(dep)
    await db.commit()
    await db.refresh(dep)

    engine = get_engine()
    sim_wl = SimWorkload(
        id=wl.id,
        deployment_id=dep.id,
        name=wl.name,
        workload_type=wl.workload_type,
        cpu_required=wl.cpu_required,
        memory_required=wl.memory_required,
        storage_required=wl.storage_required,
        priority=wl.priority,
        deadline_seconds=wl.deadline_seconds,
        expected_duration=wl.expected_duration_seconds,
        retry_limit=wl.retry_limit,
        semantic_importance=wl.semantic_importance,
        queued_at=engine.sim_time,
    )
    engine.submit_workload(sim_wl)
    # Immediately attempt scheduling
    node_id = engine.schedule_workload(dep.id, data.scheduling_policy.value)
    if node_id:
        dep.node_id = node_id
        dep.status = WorkloadStatus.RUNNING
        dep.scheduling_rationale = sim_wl.scheduling_rationale
        await db.commit()

    return {"deployment_id": dep.id, "workload_id": wl.id, "status": sim_wl.status.value, "node_id": node_id}


@router.get("/{deployment_id}")
async def get_workload(deployment_id: str, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(WorkloadDeployment).where(WorkloadDeployment.id == deployment_id))
    dep = result.scalar_one_or_none()
    if not dep:
        raise HTTPException(404, "Deployment not found")
    sim = get_engine().workloads.get(deployment_id)
    return {
        "deployment_id": dep.id,
        "workload_id": dep.workload_id,
        "node_id": dep.node_id,
        "status": sim.status.value if sim else dep.status.value,
        "scheduling_rationale": sim.scheduling_rationale if sim else dep.scheduling_rationale,
        "retry_count": sim.retry_count if sim else dep.retry_count,
        "error_message": sim.error_message if sim else dep.error_message,
    }


@router.post("/{deployment_id}/cancel")
async def cancel_workload(
    deployment_id: str,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR)),
):
    result = await db.execute(select(WorkloadDeployment).where(WorkloadDeployment.id == deployment_id))
    dep = result.scalar_one_or_none()
    if not dep:
        raise HTTPException(404, "Deployment not found")
    sim = get_engine().workloads.get(deployment_id)
    if sim:
        sim.status = WorkloadStatus.CANCELLED
    dep.status = WorkloadStatus.CANCELLED
    await db.commit()
    return {"status": "cancelled", "deployment_id": deployment_id}

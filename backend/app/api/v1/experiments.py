from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional
import uuid, json
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.db import Experiment, SchedulingPolicy, UserRole

router = APIRouter(prefix="/experiments", tags=["experiments"])

PREDEFINED_SCENARIOS = {
    "SCENARIO_A": {"name": "Healthy Orbital Compute Network", "description": "Baseline performance with full connectivity"},
    "SCENARIO_B": {"name": "Bandwidth-Constrained Network", "description": "Reduced bandwidth, investigate local processing"},
    "SCENARIO_C": {"name": "Semantically Aware Downlink", "description": "Prioritize high-value observations under constraints"},
    "SCENARIO_D": {"name": "Satellite Node Failure", "description": "Measure failure detection and workload recovery"},
    "SCENARIO_E": {"name": "Network Partition and Reconnection", "description": "Examine queued workloads and state reconciliation"},
    "SCENARIO_F": {"name": "Multi-Operator Coordination", "description": "Test secure resource-sharing policies"},
    "SCENARIO_G": {"name": "Edge vs Cloud Inference", "description": "Evaluate latency, traffic and compute utilization"},
}


class ExperimentCreate(BaseModel):
    name: str
    scenario: str
    scheduling_policy: SchedulingPolicy
    random_seed: int = 42
    config: dict = {}


@router.get("/scenarios")
async def list_scenarios(_=Depends(get_current_user)):
    return PREDEFINED_SCENARIOS


@router.get("")
async def list_experiments(db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(Experiment).order_by(Experiment.created_at.desc()))
    return result.scalars().all()


@router.post("", status_code=201)
async def create_experiment(
    data: ExperimentCreate,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR)),
):
    exp = Experiment(
        id=str(uuid.uuid4()),
        name=data.name,
        scenario=data.scenario,
        scheduling_policy=data.scheduling_policy,
        random_seed=data.random_seed,
        config_json=json.dumps(data.config),
        status="pending",
    )
    db.add(exp)
    await db.commit()
    await db.refresh(exp)
    return exp


@router.get("/{experiment_id}/results")
async def get_results(experiment_id: str, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(Experiment).where(Experiment.id == experiment_id))
    exp = result.scalar_one_or_none()
    if not exp:
        raise HTTPException(404, "Experiment not found")
    return {"experiment_id": exp.id, "status": exp.status, "results": json.loads(exp.results_json or "{}")}


@router.get("/{experiment_id}/export")
async def export_experiment(experiment_id: str, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(Experiment).where(Experiment.id == experiment_id))
    exp = result.scalar_one_or_none()
    if not exp:
        raise HTTPException(404, "Experiment not found")
    return {
        "experiment_id": exp.id,
        "name": exp.name,
        "scenario": exp.scenario,
        "scheduling_policy": exp.scheduling_policy,
        "random_seed": exp.random_seed,
        "config": json.loads(exp.config_json),
        "results": json.loads(exp.results_json or "{}"),
        "status": exp.status,
        "created_at": exp.created_at.isoformat(),
        "completed_at": exp.completed_at.isoformat() if exp.completed_at else None,
        "simulation_note": "All results are from software simulation. Not real satellite data.",
    }

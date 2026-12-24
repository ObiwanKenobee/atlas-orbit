from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from app.core.security import require_role
from app.models.db import UserRole
from app.simulation.engine import get_engine, SimulationStatus

router = APIRouter(prefix="/simulation", tags=["simulation"])


class SimConfig(BaseModel):
    speed_multiplier: Optional[float] = None
    scenario: Optional[str] = None
    seed: Optional[int] = None


@router.get("/state")
async def get_state():
    engine = get_engine()
    return {
        **engine.get_metrics(),
        "speed_multiplier": engine.speed_multiplier,
        "scenario": engine.scenario,
        "seed": engine.seed,
    }


@router.post("/start")
async def start(_=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR))):
    engine = get_engine()
    engine.start()
    return {"status": engine.status.value}


@router.post("/pause")
async def pause(_=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR))):
    engine = get_engine()
    engine.pause()
    return {"status": engine.status.value}


@router.post("/resume")
async def resume(_=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR))):
    engine = get_engine()
    engine.resume()
    return {"status": engine.status.value}


@router.post("/step")
async def step(_=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR))):
    engine = get_engine()
    events = engine.step()
    return {"tick": engine.tick, "sim_time": engine.sim_time, "events": [{"type": e.event_type, "detail": e.detail} for e in events]}


@router.post("/reset")
async def reset(config: SimConfig = SimConfig(), _=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR))):
    engine = get_engine()
    engine.reset(seed=config.seed)
    if config.speed_multiplier:
        engine.speed_multiplier = config.speed_multiplier
    if config.scenario:
        engine.scenario = config.scenario
    return {"status": engine.status.value, "seed": engine.seed}


@router.patch("/config")
async def configure(config: SimConfig, _=Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR))):
    engine = get_engine()
    if config.speed_multiplier is not None:
        engine.speed_multiplier = config.speed_multiplier
    if config.scenario is not None:
        engine.scenario = config.scenario
    return {"speed_multiplier": engine.speed_multiplier, "scenario": engine.scenario}

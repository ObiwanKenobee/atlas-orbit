from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import List, Optional
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.db import InferenceResult, UserRole
from app.simulation.inference import run_inference, generate_observation_sample
from app.simulation.engine import get_engine
import uuid

router = APIRouter(prefix="/inference", tags=["inference"])


class InferenceRequest(BaseModel):
    node_id: str
    features: Optional[List[float]] = None  # if None, generate synthetic sample


@router.post("")
async def infer(
    req: InferenceRequest,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    engine = get_engine()
    node = engine.nodes.get(req.node_id)
    if not node:
        raise HTTPException(404, "Node not found in simulation")

    features = req.features
    if features is None:
        sample = generate_observation_sample()
        features = sample["features"]

    result = run_inference(features)

    # Add simulated network latency based on node type
    latency_overhead = {
        "leo_satellite": 250.0,
        "ground_station": 50.0,
        "edge_gateway": 20.0,
        "cloud_node": 10.0,
    }.get(node.node_type, 50.0)

    total_latency = result["inference_latency_ms"] + latency_overhead

    record = InferenceResult(
        id=str(uuid.uuid4()),
        node_id=req.node_id,
        model_version=result["model_version"],
        input_features=str(features),
        predicted_class=result["predicted_class"],
        confidence=result["confidence"],
        inference_latency_ms=total_latency,
        semantic_importance=result["semantic_importance"],
    )
    db.add(record)
    await db.commit()

    return {
        **result,
        "inference_latency_ms": round(total_latency, 3),
        "node_id": req.node_id,
        "node_name": node.name,
        "node_type": node.node_type,
        "latency_breakdown": {
            "model_inference_ms": result["inference_latency_ms"],
            "network_overhead_ms": latency_overhead,
        },
        "record_id": record.id,
    }


@router.get("/results")
async def list_results(db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    result = await db.execute(select(InferenceResult).order_by(InferenceResult.created_at.desc()).limit(100))
    records = result.scalars().all()
    return [
        {
            "id": r.id,
            "node_id": r.node_id,
            "predicted_class": r.predicted_class,
            "confidence": r.confidence,
            "inference_latency_ms": r.inference_latency_ms,
            "semantic_importance": r.semantic_importance,
            "model_version": r.model_version,
            "created_at": r.created_at.isoformat(),
        }
        for r in records
    ]


@router.get("/sample")
async def get_sample(_=Depends(get_current_user)):
    return generate_observation_sample()

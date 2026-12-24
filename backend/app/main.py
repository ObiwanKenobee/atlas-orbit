import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from app.core.database import init_db, AsyncSessionLocal
from app.core.config import get_settings
from app.services.seed import seed_database
from app.services.sim_loop import simulation_loop
from app.simulation.metrics import registry, update_from_engine
from app.simulation.engine import get_engine
from app.simulation.inference import get_model
from app.api.v1 import auth, nodes, network, workloads, simulation, inference, events, experiments

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    async with AsyncSessionLocal() as db:
        await seed_database(db)
    # Pre-load AI model
    get_model()
    # Start simulation background loop
    task = asyncio.create_task(simulation_loop())
    yield
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass


app = FastAPI(
    title="ATLAS ORBIT API",
    description="Distributed Edge Computing and AI Simulation Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
prefix = "/api/v1"
app.include_router(auth.router, prefix=prefix)
app.include_router(nodes.router, prefix=prefix)
app.include_router(network.router, prefix=prefix)
app.include_router(workloads.router, prefix=prefix)
app.include_router(simulation.router, prefix=prefix)
app.include_router(inference.router, prefix=prefix)
app.include_router(events.router, prefix=prefix)
app.include_router(experiments.router, prefix=prefix)


@app.get("/metrics")
async def metrics():
    update_from_engine(get_engine())
    return Response(generate_latest(registry), media_type=CONTENT_TYPE_LATEST)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "atlas-orbit-api"}


# WebSocket endpoint at /api/v1/ws/events
@app.websocket("/api/v1/ws/events")
async def ws_events(websocket):
    from app.api.v1.events import websocket_events
    await websocket_events(websocket)

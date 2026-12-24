"""
Background simulation loop.
Runs as an asyncio task; advances the engine each tick and broadcasts events.
"""
import asyncio
from app.simulation.engine import get_engine, SimulationStatus
from app.simulation.metrics import update_from_engine
from app.services.broadcaster import broadcaster


async def simulation_loop():
    engine = get_engine()
    while True:
        if engine.status == SimulationStatus.RUNNING:
            wall_interval = engine.tick_duration / engine.speed_multiplier
            events = engine.step()
            update_from_engine(engine)

            # Broadcast topology snapshot every tick
            await broadcaster.broadcast("tick", {
                "metrics": engine.get_metrics(),
                "topology": engine.get_topology(),
            })

            # Broadcast individual events
            for ev in events:
                await broadcaster.broadcast(ev.event_type, {
                    "sim_time": ev.sim_time,
                    **ev.detail,
                })

            await asyncio.sleep(wall_interval)
        else:
            await asyncio.sleep(0.5)

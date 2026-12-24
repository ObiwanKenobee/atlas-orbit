from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.core.security import get_current_user
from app.simulation.engine import get_engine
from app.services.broadcaster import broadcaster

router = APIRouter(prefix="/events", tags=["events"])


@router.get("")
async def get_recent_events(_=Depends(get_current_user)):
    engine = get_engine()
    # Return last 100 events
    events = engine.events[-100:]
    return [{"sim_time": e.sim_time, "type": e.event_type, "detail": e.detail} for e in events]


@router.websocket("/ws")
async def websocket_events(ws: WebSocket):
    await broadcaster.connect(ws)
    try:
        while True:
            # Keep connection alive; client sends pings
            await ws.receive_text()
    except WebSocketDisconnect:
        broadcaster.disconnect(ws)

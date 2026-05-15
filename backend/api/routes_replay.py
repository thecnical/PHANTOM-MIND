"""
PHANTOM MIND v3.0 - Replay API Routes
REST API endpoints for attack replay management
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from datetime import datetime
from loguru import logger

from models.replay import ReplaySession, ReplayEvent, ReplayMetadata


router = APIRouter(prefix="/api/replay", tags=["replay"])


# In-memory replay storage (in production, use database)
replay_storage: dict = {}
replay_events: List[ReplayEvent] = []


@router.get("/sessions", response_model=List[ReplayMetadata])
async def get_replay_sessions(
    attacker_id: Optional[str] = Query(None, description="Filter by attacker ID"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """Get all replay session metadata"""
    sessions = list(replay_storage.values())
    
    if attacker_id:
        sessions = [s for s in sessions if s.attacker_id == attacker_id]
    
    metadata_list = []
    for session in sessions:
        metadata = ReplayMetadata(
            replay_id=session.replay_id,
            attacker_id=session.attacker_id,
            created_at=session.start_time,
            event_count=session.total_events,
            duration_seconds=session.duration_seconds,
            phases=session.summary.get('phases', [])
        )
        metadata_list.append(metadata)
    
    return metadata_list[offset:offset+limit]


@router.get("/sessions/{replay_id}", response_model=ReplaySession)
async def get_replay_session(replay_id: str):
    """Get specific replay session by ID"""
    if replay_id not in replay_storage:
        raise HTTPException(status_code=404, detail="Replay session not found")
    return replay_storage[replay_id]


@router.get("/sessions/attacker/{attacker_id}", response_model=List[ReplayMetadata])
async def get_replay_sessions_by_attacker(attacker_id: str):
    """Get all replay sessions for specific attacker"""
    sessions = [s for s in replay_storage.values() 
                if s.attacker_id == attacker_id]
    
    metadata_list = []
    for session in sessions:
        metadata = ReplayMetadata(
            replay_id=session.replay_id,
            attacker_id=session.attacker_id,
            created_at=session.start_time,
            event_count=session.total_events,
            duration_seconds=session.duration_seconds,
            phases=session.summary.get('phases', [])
        )
        metadata_list.append(metadata)
    
    return metadata_list


@router.post("/sessions", response_model=ReplaySession)
async def create_replay_session(session: ReplaySession):
    """Create a new replay session"""
    if session.replay_id in replay_storage:
        raise HTTPException(status_code=400, detail="Replay session already exists")
    
    replay_storage[session.replay_id] = session
    logger.info(f"Created replay session: {session.replay_id}")
    
    return session


@router.get("/events/{replay_id}", response_model=List[ReplayEvent])
async def get_replay_events(replay_id: str):
    """Get events for specific replay session"""
    if replay_id not in replay_storage:
        raise HTTPException(status_code=404, detail="Replay session not found")
    
    return replay_storage[replay_id].events


@router.post("/events", response_model=ReplayEvent)
async def add_replay_event(event: ReplayEvent):
    """Add an event to replay storage"""
    replay_events.append(event)
    logger.info(f"Added replay event: {event.event_id}")
    
    return event


@router.get("/export/{replay_id}")
async def export_replay(replay_id: str, format: str = Query("json", description="Export format")):
    """Export replay session in specified format"""
    if replay_id not in replay_storage:
        raise HTTPException(status_code=404, detail="Replay session not found")
    
    session = replay_storage[replay_id]
    
    if format == "json":
        return session.model_dump()
    elif format == "csv":
        # Simple CSV export
        csv_lines = ["event_id,attacker_id,timestamp,event_type,action"]
        for event in session.events:
            csv_lines.append(f"{event.event_id},{event.attacker_id},{event.timestamp},{event.event_type},{event.action}")
        return {"format": "csv", "data": "\n".join(csv_lines)}
    else:
        raise HTTPException(status_code=400, detail="Unsupported format")


@router.delete("/sessions/{replay_id}")
async def delete_replay_session(replay_id: str):
    """Delete a replay session"""
    if replay_id not in replay_storage:
        raise HTTPException(status_code=404, detail="Replay session not found")
    
    del replay_storage[replay_id]
    logger.info(f"Deleted replay session: {replay_id}")
    
    return {"message": "Replay session deleted successfully"}

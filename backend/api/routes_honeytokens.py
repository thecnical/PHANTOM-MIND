"""
PHANTOM MIND v3.0 - Honeytoken API Routes
REST API endpoints for honeytoken management
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from datetime import datetime
from loguru import logger

from models.honeytoken import Honeytoken, HoneytokenEvent


router = APIRouter(prefix="/api/honeytokens", tags=["honeytokens"])


# In-memory honeytoken storage (in production, use database)
honeytoken_storage: dict = {}
honeytoken_events: List[HoneytokenEvent] = []


@router.get("/", response_model=List[Honeytoken])
async def get_all_honeytokens(
    status: Optional[str] = Query(None, description="Filter by status"),
    token_type: Optional[str] = Query(None, description="Filter by type"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """Get all honeytokens with optional filters"""
    tokens = list(honeytoken_storage.values())
    
    if status:
        tokens = [t for t in tokens if t.status == status]
    if token_type:
        tokens = [t for t in tokens if t.token_type == token_type]
    
    return tokens[offset:offset+limit]


@router.get("/{token_id}", response_model=Honeytoken)
async def get_honeytoken(token_id: str):
    """Get specific honeytoken by ID"""
    if token_id not in honeytoken_storage:
        raise HTTPException(status_code=404, detail="Honeytoken not found")
    return honeytoken_storage[token_id]


@router.get("/attacker/{attacker_id}", response_model=List[Honeytoken])
async def get_honeytokens_by_attacker(attacker_id: str):
    """Get all honeytokens accessed by specific attacker"""
    tokens = [t for t in honeytoken_storage.values() 
              if t.attacker_id == attacker_id]
    return tokens


@router.post("/", response_model=Honeytoken)
async def create_honeytoken(token: Honeytoken):
    """Create a new honeytoken"""
    if token.token_id in honeytoken_storage:
        raise HTTPException(status_code=400, detail="Honeytoken already exists")
    
    token.created_at = token.created_at or datetime.now().isoformat()
    if token.status == "planted" and not token.planted_at:
        token.planted_at = datetime.now().isoformat()
    
    honeytoken_storage[token.token_id] = token
    logger.info(f"Created honeytoken: {token.token_id}")
    
    return token


@router.post("/{token_id}/access")
async def mark_honeytoken_accessed(token_id: str, attacker_id: str, 
                                  source_ip: str, user_agent: str):
    """Mark honeytoken as accessed"""
    if token_id not in honeytoken_storage:
        raise HTTPException(status_code=404, detail="Honeytoken not found")
    
    token = honeytoken_storage[token_id]
    token.status = "accessed"
    token.accessed_at = datetime.now().isoformat()
    token.attacker_id = attacker_id
    token.metadata['source_ip'] = source_ip
    token.metadata['user_agent'] = user_agent
    
    # Log event
    event = HoneytokenEvent(
        event_id=str(datetime.now().timestamp()),
        token_id=token_id,
        timestamp=datetime.now().isoformat(),
        source_ip=source_ip,
        user_agent=user_agent,
        action_taken="access",
        event_type="access",
        attacker_id=attacker_id
    )
    honeytoken_events.append(event)
    
    logger.info(f"Honeytoken {token_id} accessed by {attacker_id}")
    
    return token


@router.post("/{token_id}/trigger")
async def mark_honeytoken_triggered(token_id: str, action_taken: str):
    """Mark honeytoken as triggered"""
    if token_id not in honeytoken_storage:
        raise HTTPException(status_code=404, detail="Honeytoken not found")
    
    token = honeytoken_storage[token_id]
    token.status = "triggered"
    token.triggered_at = datetime.now().isoformat()
    token.metadata['action_taken'] = action_taken
    
    # Log event
    event = HoneytokenEvent(
        event_id=str(datetime.now().timestamp()),
        token_id=token_id,
        timestamp=datetime.now().isoformat(),
        source_ip=token.metadata.get('source_ip', 'unknown'),
        user_agent=token.metadata.get('user_agent', 'unknown'),
        action_taken=action_taken,
        event_type="trigger",
        attacker_id=token.attacker_id
    )
    honeytoken_events.append(event)
    
    logger.warning(f"Honeytoken {token_id} TRIGGERED - {action_taken}")
    
    return token


@router.get("/events/", response_model=List[HoneytokenEvent])
async def get_honeytoken_events(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """Get honeytoken access/trigger events"""
    return honeytoken_events[offset:offset+limit]


@router.delete("/{token_id}")
async def delete_honeytoken(token_id: str):
    """Delete a honeytoken"""
    if token_id not in honeytoken_storage:
        raise HTTPException(status_code=404, detail="Honeytoken not found")
    
    del honeytoken_storage[token_id]
    logger.info(f"Deleted honeytoken: {token_id}")
    
    return {"message": "Honeytoken deleted successfully"}

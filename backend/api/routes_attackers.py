"""
PHANTOM MIND v2.0 - Attacker Routes
REST API endpoints for attacker management
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from datetime import datetime
from api.dependencies import get_orchestrator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/attackers", tags=["attackers"])


class ActionRequest(BaseModel):
    """Request model for attacker action"""
    attacker_id: str
    type: str
    target: Optional[str] = None
    duration: Optional[float] = None
    success: Optional[bool] = True
    tool: Optional[str] = "unknown"
    payload_size: Optional[int] = 0
    error_count: Optional[int] = 0


class AttackerResetRequest(BaseModel):
    """Request model for attacker reset"""
    attacker_id: str


@router.get("/")
async def get_all_attackers(orchestrator=Depends(get_orchestrator)) -> Dict[str, Any]:
    """Get all attackers"""
    shared_state = orchestrator.get_shared_state()
    attackers = shared_state.get("attackers", {})
    return {
        "count": len(attackers),
        "attackers": attackers,
        "timestamp": datetime.now().isoformat()
    }


@router.get("/{attacker_id}")
async def get_attacker(attacker_id: str, orchestrator=Depends(get_orchestrator)) -> Dict[str, Any]:
    """Get specific attacker details"""
    shared_state = orchestrator.get_shared_state()
    
    attacker = shared_state.get("attackers", {}).get(attacker_id)
    if not attacker:
        raise HTTPException(status_code=404, detail="Attacker not found")
    
    profile = shared_state.get("profiles", {}).get(attacker_id, {})
    predictions = shared_state.get("predictions", {}).get(attacker_id, {})
    temporal_status = shared_state.get("temporal_status", {}).get(attacker_id, {})
    
    return {
        "attacker_id": attacker_id,
        "attacker": attacker,
        "profile": profile,
        "predictions": predictions,
        "temporal_status": temporal_status,
        "timestamp": datetime.now().isoformat()
    }


@router.post("/action")
async def process_action(request: ActionRequest, orchestrator=Depends(get_orchestrator)) -> Dict[str, Any]:
    """Process attacker action through all layers"""
    shared_state = orchestrator.get_shared_state()
    
    # Update attacker data
    attackers = shared_state.get("attackers", {})
    if request.attacker_id not in attackers:
        attackers[request.attacker_id] = {
            "first_seen": datetime.now().isoformat(),
            "action_count": 0
        }
    
    attackers[request.attacker_id]["action_count"] += 1
    attackers[request.attacker_id]["last_action"] = datetime.now().isoformat()
    shared_state["attackers"] = attackers
    
    # Convert to dict for processing
    action_data = request.model_dump()
    
    return {
        "status": "processed",
        "attacker_id": request.attacker_id,
        "action_type": request.type,
        "timestamp": datetime.now().isoformat()
    }


@router.post("/{attacker_id}/reset")
async def reset_attacker(attacker_id: str, orchestrator=Depends(get_orchestrator)) -> Dict[str, Any]:
    """Reset attacker data"""
    shared_state = orchestrator.get_shared_state()
    
    # Remove attacker from all layers
    attackers = shared_state.get("attackers", {})
    profiles = shared_state.get("profiles", {})
    predictions = shared_state.get("predictions", {})
    temporal_status = shared_state.get("temporal_status", {})
    
    if attacker_id in attackers:
        del attackers[attacker_id]
    if attacker_id in profiles:
        del profiles[attacker_id]
    if attacker_id in predictions:
        del predictions[attacker_id]
    if attacker_id in temporal_status:
        del temporal_status[attacker_id]
    
    # Reset engine-specific data
    for layer in orchestrator.layers.values():
        if hasattr(layer, 'reset_attacker'):
            layer.reset_attacker(attacker_id)
    
    return {
        "status": "reset",
        "attacker_id": attacker_id,
        "timestamp": datetime.now().isoformat()
    }

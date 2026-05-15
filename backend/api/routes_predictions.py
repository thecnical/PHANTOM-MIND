"""
PHANTOM MIND v2.0 - Prediction Routes
REST API endpoints for attack predictions
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
from datetime import datetime
from api.dependencies import get_orchestrator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.get("/")
async def get_all_predictions(orchestrator=Depends(get_orchestrator)) -> Dict[str, Any]:
    """Get all predictions"""
    shared_state = orchestrator.get_shared_state()
    predictions = shared_state.get("predictions", {})
    return {
        "count": len(predictions),
        "predictions": predictions,
        "timestamp": datetime.now().isoformat()
    }


@router.get("/{attacker_id}")
async def get_attacker_predictions(attacker_id: str, orchestrator=Depends(get_orchestrator)) -> Dict[str, Any]:
    """Get predictions for specific attacker"""
    shared_state = orchestrator.get_shared_state()
    predictions = shared_state.get("predictions", {}).get(attacker_id)
    
    if not predictions:
        raise HTTPException(status_code=404, detail="No predictions found for attacker")
    
    return {
        "attacker_id": attacker_id,
        "predictions": predictions,
        "timestamp": datetime.now().isoformat()
    }

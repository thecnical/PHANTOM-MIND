"""
PHANTOM MIND v2.0 - Alert Routes
REST API endpoints for alerts
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, List
from datetime import datetime
from api.dependencies import get_orchestrator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/alerts", tags=["alerts"])


class AlertAcknowledgeRequest(BaseModel):
    """Request model for alert acknowledgment"""
    alert_id: str


@router.get("/")
async def get_alerts(orchestrator=Depends(get_orchestrator)) -> Dict[str, Any]:
    """Get recent alerts"""
    shared_state = orchestrator.get_shared_state()
    alerts = shared_state.get("alerts", [])
    
    # Return last 100 alerts
    recent_alerts = alerts[-100:] if len(alerts) > 100 else alerts
    
    return {
        "count": len(recent_alerts),
        "alerts": recent_alerts,
        "timestamp": datetime.now().isoformat()
    }


@router.post("/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str, request: AlertAcknowledgeRequest, orchestrator=Depends(get_orchestrator)) -> Dict[str, Any]:
    """Acknowledge an alert"""
    shared_state = orchestrator.get_shared_state()
    alerts = shared_state.get("alerts", [])
    
    # Find and update alert
    for alert in alerts:
        if alert.get("id") == alert_id or str(alert.get("timestamp", "")) == alert_id:
            alert["acknowledged"] = True
            alert["acknowledged_at"] = datetime.now().isoformat()
            return {
                "status": "acknowledged",
                "alert_id": alert_id,
                "timestamp": datetime.now().isoformat()
            }
    
    raise HTTPException(status_code=404, detail="Alert not found")

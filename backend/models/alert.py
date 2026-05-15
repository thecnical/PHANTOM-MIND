"""
PHANTOM MIND v2.0 - Alert Models
Pydantic models for alert data
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class Alert(BaseModel):
    """Alert model"""
    id: Optional[str] = None
    level: str = Field(..., description="Alert level: INFO, WARNING, CRITICAL, IMMINENT")
    message: str
    attacker_id: Optional[str] = None
    timestamp: str
    type: Optional[str] = None
    acknowledged: bool = False
    acknowledged_at: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "level": "CRITICAL",
                "message": "Attacker temporal delay complete, action imminent",
                "attacker_id": "attacker_123",
                "timestamp": "2026-01-01T00:08:00",
                "type": "temporal_release_complete",
                "acknowledged": False
            }
        }

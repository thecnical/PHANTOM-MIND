"""
PHANTOM MIND v2.0 - Snapshot Models
Pydantic models for temporal snapshot data
"""

from pydantic import BaseModel
from typing import Dict, Any, Optional


class Snapshot(BaseModel):
    """Temporal snapshot model"""
    snapshot_id: str
    attacker_id: str
    timestamp: str
    profile: Dict[str, Any]
    frozen_at: str
    expires_at: str
    state: str = "frozen"
    
    class Config:
        json_schema_extra = {
            "example": {
                "snapshot_id": "attacker_123_1234567890",
                "attacker_id": "attacker_123",
                "timestamp": "2026-01-01T00:00:00",
                "profile": {"classification": "SCRIPT_KIDDIE"},
                "frozen_at": "2026-01-01T00:00:00",
                "expires_at": "2026-01-01T00:10:00",
                "state": "frozen"
            }
        }

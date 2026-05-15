"""
PHANTOM MIND v2.0 - Attacker Models
Pydantic models for attacker data
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class Attacker(BaseModel):
    """Attacker model"""
    attacker_id: str
    first_seen: str
    action_count: int = 0
    last_action: Optional[str] = None
    ip: Optional[str] = None
    score: float = 0.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "attacker_id": "attacker_123",
                "first_seen": "2026-01-01T00:00:00",
                "action_count": 15,
                "last_action": "2026-01-01T00:05:00",
                "ip": "192.168.1.100",
                "score": 2.5
            }
        }


class AttackerProfile(BaseModel):
    """Attacker profile model"""
    attacker_id: str
    first_seen: str
    actions_analyzed: int = 0
    classification: str = "UNKNOWN"
    confidence: float = 0.0
    speed_score: float = 0.0
    knowledge_level: int = 0
    tool_signatures: List[str] = []
    timing_pattern: str = "unknown"
    persistence_score: float = 0.0
    burst_detected: bool = False
    counter_strategy: str = "Monitor"
    last_updated: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "attacker_id": "attacker_123",
                "first_seen": "2026-01-01T00:00:00",
                "actions_analyzed": 20,
                "classification": "SCRIPT_KIDDIE",
                "confidence": 0.85,
                "speed_score": 90.0,
                "knowledge_level": 30,
                "tool_signatures": ["nmap", "curl"],
                "timing_pattern": "variable",
                "persistence_score": 2.0,
                "burst_detected": True,
                "counter_strategy": "Deploy honeypots",
                "last_updated": "2026-01-01T00:05:00"
            }
        }

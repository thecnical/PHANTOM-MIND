"""
PHANTOM MIND v3.0 - Replay Models
Attack replay event Pydantic models
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class ReplayEvent(BaseModel):
    """Single event in attack replay"""
    event_id: str = Field(description="Unique event ID")
    attacker_id: str = Field(description="Attacker ID")
    timestamp: str = Field(description="Event timestamp")
    event_type: str = Field(description="Type of event")
    source_ip: Optional[str] = Field(None, description="Source IP address")
    target: Optional[str] = Field(None, description="Target address")
    action: str = Field(description="Action taken")
    data: Dict[str, Any] = Field(default_factory=dict, description="Event data")
    kill_chain_phase: Optional[str] = Field(None, description="Kill chain phase")


class ReplaySession(BaseModel):
    """Complete attack replay session"""
    replay_id: str = Field(description="Unique replay session ID")
    attacker_id: str = Field(description="Attacker ID")
    start_time: str = Field(description="Session start timestamp")
    end_time: str = Field(description="Session end timestamp")
    events: List[ReplayEvent] = Field(description="List of events in session")
    total_events: int = Field(description="Total number of events")
    duration_seconds: int = Field(description="Duration in seconds")
    summary: Dict[str, Any] = Field(default_factory=dict, description="Session summary")


class ReplayMetadata(BaseModel):
    """Metadata for replay sessions"""
    replay_id: str = Field(description="Replay session ID")
    attacker_id: str = Field(description="Attacker ID")
    created_at: str = Field(description="Creation timestamp")
    event_count: int = Field(description="Number of events")
    duration_seconds: int = Field(description="Duration in seconds")
    phases: List[str] = Field(description="Kill chain phases observed")

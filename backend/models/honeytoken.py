"""
PHANTOM MIND v3.0 - Honeytoken Models
Honeytoken Pydantic models
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class Honeytoken(BaseModel):
    """Honeytoken base model"""
    token_id: str = Field(description="Unique token ID (UUID4)")
    token_type: str = Field(description="Type of honeytoken (credential, document, database, etc.)")
    status: str = Field(description="Status: planted/accessed/triggered")
    created_at: str = Field(description="Creation timestamp")
    planted_at: Optional[str] = Field(None, description="When token was planted")
    accessed_at: Optional[str] = Field(None, description="When token was first accessed")
    triggered_at: Optional[str] = Field(None, description="When token was triggered")
    attacker_id: Optional[str] = Field(None, description="Attacker who accessed token")
    location: str = Field(description="Where token is planted")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class CredentialHoneytoken(BaseModel):
    """Credential-specific honeytoken"""
    token_id: str = Field(description="Unique token ID")
    service: str = Field(description="Service type (SSH, RDP, DB, API)")
    username: str = Field(description="Fake username")
    password: str = Field(description="Fake password")
    api_key: Optional[str] = Field(None, description="Fake API key")
    database: Optional[str] = Field(None, description="Database name")
    port: Optional[int] = Field(None, description="Port number")
    status: str = Field(description="Status: planted/accessed/triggered")
    created_at: str = Field(description="Creation timestamp")


class DocumentHoneytoken(BaseModel):
    """Document-specific honeytoken"""
    token_id: str = Field(description="Unique token ID")
    doc_type: str = Field(description="Document type")
    filename: str = Field(description="Fake filename")
    content: str = Field(description="Fake document content")
    tracking_pixel: str = Field(description="Tracking pixel ID")
    status: str = Field(description="Status: planted/accessed/triggered")
    created_at: str = Field(description="Creation timestamp")


class DatabaseHoneytoken(BaseModel):
    """Database-specific honeytoken"""
    token_id: str = Field(description="Unique token ID")
    schema_type: str = Field(description="Database schema type")
    tables: list = Field(description="Table names")
    canary_token: str = Field(description="Canary token embedded in data")
    status: str = Field(description="Status: planted/accessed/triggered")
    created_at: str = Field(description="Creation timestamp")


class HoneytokenEvent(BaseModel):
    """Event when honeytoken is accessed"""
    event_id: str = Field(description="Unique event ID")
    token_id: str = Field(description="Token ID that was triggered")
    timestamp: str = Field(description="Event timestamp")
    source_ip: str = Field(description="Attacker IP address")
    user_agent: str = Field(description="User agent string")
    action_taken: str = Field(description="What attacker did with token")
    event_type: str = Field(description="Type of event")
    attacker_id: Optional[str] = Field(None, description="Attacker ID")

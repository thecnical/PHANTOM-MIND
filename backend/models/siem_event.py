"""
PHANTOM MIND v4.0 - SIEM Event Models
Pydantic models for SIEM integration
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class SecurityEvent(BaseModel):
    """Security event to forward to SIEM"""
    event_id: str = Field(description="Unique event ID")
    timestamp: str = Field(description="Event timestamp")
    attacker_id: str = Field(description="Attacker identifier")
    technique_id: Optional[str] = Field(None, description="MITRE Technique ID")
    tactic: Optional[str] = Field(None, description="MITRE Tactic")
    severity: str = Field(description="LOW/MEDIUM/HIGH/CRITICAL")
    event_type: str = Field(description="Type of event")
    raw_data: Dict[str, Any] = Field(default_factory=dict, description="Raw event data")
    source_ip: Optional[str] = Field(None, description="Source IP address")
    target: Optional[str] = Field(None, description="Target system")
    description: str = Field(description="Event description")


class SplunkEvent(BaseModel):
    """Splunk HEC event format"""
    time: str = Field(description="Event time (Unix timestamp)")
    source: str = Field(default="phantom_mind")
    sourcetype: str = Field(default="phantom_mind:attack_event")
    index: str = Field(default="phantom_mind")
    host: str = Field(default="phantom-mind-server")
    event: SecurityEvent = Field(description="The security event")


class ELKDocument(BaseModel):
    """Elasticsearch document format"""
    timestamp: str = Field(description="Document timestamp")
    attacker_id: str = Field(description="Attacker ID")
    technique_id: Optional[str] = Field(None, description="MITRE Technique")
    tactic: Optional[str] = Field(None, description="MITRE Tactic")
    severity: str = Field(description="Event severity")
    event_type: str = Field(description="Event type")
    description: str = Field(description="Description")
    source_ip: Optional[str] = Field(None, description="Source IP")
    target: Optional[str] = Field(None, description="Target")
    raw_data: Dict[str, Any] = Field(default_factory=dict, description="Raw data")


class ConnectionStatus(BaseModel):
    """SIEM connection status"""
    siem_type: str = Field(description="splunk or elk")
    connected: bool = Field(description="Connection status")
    latency_ms: float = Field(description="Connection latency in ms")
    error_message: Optional[str] = Field(None, description="Error if failed")
    last_check: str = Field(description="Last check timestamp")


class SIEMConfig(BaseModel):
    """SIEM configuration"""
    splunk_hec_url: Optional[str] = Field(None, description="Splunk HEC URL")
    splunk_hec_token: Optional[str] = Field(None, description="Splunk HEC token")
    splunk_index: str = Field(default="phantom_mind", description="Splunk index")
    elk_url: Optional[str] = Field(None, description="Elasticsearch URL")
    elk_username: Optional[str] = Field(None, description="ELK username")
    elk_password: Optional[str] = Field(None, description="ELK password")
    elk_index_prefix: str = Field(default="phantom-mind", description="ELK index prefix")
    siem_enabled: str = Field(default="none", description="splunk|elk|both|none")

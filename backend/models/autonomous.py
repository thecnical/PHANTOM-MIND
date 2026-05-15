"""
PHANTOM MIND v5.0 - Autonomous Defense Models
Pydantic v2 models for autonomous defense operations
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum


class DefenseActionType(str, Enum):
    """Types of autonomous defense actions"""
    BLOCK_IP = "block_ip"
    BLOCK_PORT = "block_port"
    ISOLATE_HOST = "isolate_host"
    KILL_PROCESS = "kill_process"
    RESET_CREDENTIALS = "reset_credentials"
    DISABLE_ACCOUNT = "disable_account"
    ALERT_ONLY = "alert_only"


class DefenseStatus(str, Enum):
    """Status of defense actions"""
    PENDING = "pending"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


class DefenseRule(BaseModel):
    """Autonomous defense rule"""
    rule_id: str = Field(..., description="Rule identifier")
    name: str = Field(..., description="Rule name")
    description: str = Field(..., description="Rule description")
    action_type: DefenseActionType = Field(..., description="Action type")
    condition: Dict[str, Any] = Field(..., description="Trigger condition")
    severity_threshold: str = Field(default="HIGH", description="Minimum severity to trigger")
    auto_approve: bool = Field(default=False, description="Auto-approve without human review")
    cooldown_seconds: int = Field(default=300, description="Cooldown between executions")
    enabled: bool = Field(default=True, description="Rule enabled status")


class DefenseAction(BaseModel):
    """Executed defense action"""
    action_id: str = Field(..., description="Action identifier")
    rule_id: str = Field(..., description="Triggered rule ID")
    session_id: str = Field(..., description="Associated session ID")
    action_type: DefenseActionType = Field(..., description="Action type")
    target: str = Field(..., description="Target (IP, host, etc.)")
    status: DefenseStatus = Field(default=DefenseStatus.PENDING, description="Action status")
    triggered_at: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Trigger timestamp")
    completed_at: Optional[str] = Field(None, description="Completion timestamp")
    result: Optional[str] = Field(None, description="Execution result")
    rollback_action_id: Optional[str] = Field(None, description="Rollback action ID")


class DefenseWhitelist(BaseModel):
    """Whitelist entry for autonomous defense"""
    entry_id: str = Field(..., description="Entry identifier")
    type: str = Field(..., description="Entry type: ip, hostname, user, process")
    value: str = Field(..., description="Whitelisted value")
    reason: str = Field(..., description="Reason for whitelist")
    added_at: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Added timestamp")
    expires_at: Optional[str] = Field(None, description="Expiration timestamp")


class DefenseStats(BaseModel):
    """Autonomous defense statistics"""
    total_actions: int = Field(default=0, description="Total actions executed")
    successful_actions: int = Field(default=0, description="Successful actions")
    failed_actions: int = Field(default=0, description="Failed actions")
    blocked_ips: int = Field(default=0, description="IPs blocked")
    isolated_hosts: int = Field(default=0, description="Hosts isolated")
    auto_approved: int = Field(default=0, description="Auto-approved actions")
    manual_approved: int = Field(default=0, description="Manually approved actions")
    rollbacks_performed: int = Field(default=0, description="Rollbacks performed")


class DefenseRequest(BaseModel):
    """Request to execute defense action"""
    rule_id: str = Field(..., description="Rule ID to execute")
    session_id: str = Field(..., description="Session ID")
    target: str = Field(..., description="Action target")
    auto_approve: bool = Field(default=False, description="Auto-approve without review")

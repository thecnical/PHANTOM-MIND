"""
PHANTOM MIND v4.0 - MITRE ATT&CK Models
Pydantic models for MITRE ATT&CK framework integration
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class MitreTechnique(BaseModel):
    """MITRE ATT&CK Technique mapping"""
    technique_id: str = Field(description="MITRE Technique ID (e.g. T1046)")
    name: str = Field(description="Technique name")
    tactic: str = Field(description="Associated tactic (e.g. Reconnaissance)")
    sub_technique_id: Optional[str] = Field(None, description="Sub-technique ID if applicable")
    confidence: float = Field(description="Mapping confidence 0.0-1.0")
    timestamp: str = Field(description="When mapping was created")
    description: Optional[str] = Field(None, description="Technique description")


class TacticChain(BaseModel):
    """Ordered chain of MITRE tactics for a session"""
    session_id: str = Field(description="Attack session identifier")
    tactics_in_order: List[str] = Field(description="Tactics in chronological order")
    techniques_per_tactic: Dict[str, List[str]] = Field(description="Techniques grouped by tactic")
    completion_percentage: float = Field(description="Percentage of kill chain completed")
    duration_minutes: float = Field(description="Session duration in minutes")
    successful_techniques: List[str] = Field(description="Techniques that succeeded")
    attempted_techniques: List[str] = Field(description="Techniques that were attempted")


class Mitigation(BaseModel):
    """MITRE ATT&CK Mitigation"""
    mitigation_id: str = Field(description="MITRE Mitigation ID (e.g. M1041)")
    name: str = Field(description="Mitigation name")
    description: str = Field(description="Mitigation description")
    implementation_effort: str = Field(description="Low/Medium/High")
    impact_score: float = Field(description="Impact score 0.0-1.0")
    priority: int = Field(description="Priority 1-10")
    technique_ids: List[str] = Field(description="Techniques this mitigation covers")


class CoverageReport(BaseModel):
    """MITRE ATT&CK Coverage analysis report"""
    session_id: str = Field(description="Session identifier")
    total_techniques: int = Field(description="Total unique techniques in ATT&CK matrix")
    detected: int = Field(description="Techniques detected")
    missed: int = Field(description="Techniques not detected")
    coverage_percentage: float = Field(description="Detection coverage percentage")
    gaps: List[str] = Field(description="Blind spots - techniques not detected")
    matrix_by_tactic: Dict[str, Dict[str, Any]] = Field(description="Coverage per tactic")


class AttackNavigatorLayer(BaseModel):
    """MITRE ATT&CK Navigator JSON layer"""
    name: str = Field(default="PHANTOM MIND Detection Layer")
    version: str = Field(default="4.5")
    domain: str = Field(default="enterprise-attack")
    techniques: List[Dict[str, Any]] = Field(description="Techniques with color/score")
    gradient: Dict[str, Any] = Field(default_factory=lambda: {
        "colors": ["#ffffff", "#ff0000"],
        "minValue": 0,
        "maxValue": 100
    })


class AttackerAction(BaseModel):
    """Raw attacker action to be mapped"""
    action_id: str = Field(description="Unique action ID")
    attacker_id: str = Field(description="Attacker ID")
    action_type: str = Field(description="Type of action (scan, exploit, etc.)")
    raw_data: Dict[str, Any] = Field(description="Raw action data")
    timestamp: str = Field(description="Action timestamp")
    source_ip: Optional[str] = Field(None, description="Source IP")
    target: Optional[str] = Field(None, description="Target system")

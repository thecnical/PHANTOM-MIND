"""
PHANTOM MIND v5.0 - Compliance Engine Models
Pydantic v2 models for compliance reporting
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum


class ComplianceFramework(str, Enum):
    """Compliance frameworks"""
    SOC2 = "soc2"
    ISO27001 = "iso27001"
    NIST_CSF = "nist_csf"
    PCI_DSS = "pci_dss"
    HIPAA = "hipaa"
    GDPR = "gdpr"


class ControlStatus(str, Enum):
    """Control status"""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PARTIALLY_COMPLIANT = "partially_compliant"
    NOT_APPLICABLE = "not_applicable"
    PENDING_REVIEW = "pending_review"


class ComplianceControl(BaseModel):
    """Compliance control"""
    control_id: str = Field(..., description="Control identifier")
    framework: ComplianceFramework = Field(..., description="Compliance framework")
    title: str = Field(..., description="Control title")
    description: str = Field(..., description="Control description")
    status: ControlStatus = Field(..., description="Control status")
    evidence: List[str] = Field(default_factory=list, description="Evidence of compliance")
    last_assessed: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Last assessment date")
    notes: Optional[str] = Field(None, description="Assessment notes")


class ComplianceReport(BaseModel):
    """Compliance report"""
    report_id: str = Field(..., description="Report identifier")
    framework: ComplianceFramework = Field(..., description="Compliance framework")
    tenant_id: str = Field(..., description="Tenant ID")
    generated_at: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Generation timestamp")
    overall_score: float = Field(..., ge=0.0, le=100.0, description="Overall compliance score")
    controls_assessed: int = Field(default=0, description="Number of controls assessed")
    controls_compliant: int = Field(default=0, description="Number of compliant controls")
    controls_non_compliant: int = Field(default=0, description="Number of non-compliant controls")
    gaps_identified: List[str] = Field(default_factory=list, description="Identified gaps")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations")


class DailyBriefing(BaseModel):
    """Daily security briefing"""
    briefing_id: str = Field(..., description="Briefing identifier")
    tenant_id: str = Field(..., description="Tenant ID")
    date: str = Field(..., description="Briefing date")
    summary: str = Field(..., description="Executive summary")
    critical_events: List[str] = Field(default_factory=list, description="Critical security events")
    threat_intel_summary: str = Field(..., description="Threat intelligence summary")
    compliance_status: Dict[str, str] = Field(default_factory=dict, description="Compliance status by framework")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations")
    generated_at: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Generation timestamp")


class ComplianceAuditLog(BaseModel):
    """Compliance audit log entry"""
    log_id: str = Field(..., description="Log identifier")
    tenant_id: str = Field(..., description="Tenant ID")
    framework: ComplianceFramework = Field(..., description="Compliance framework")
    control_id: str = Field(..., description="Control ID")
    action: str = Field(..., description="Action performed")
    performed_by: str = Field(..., description="Who performed the action")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Action timestamp")
    details: Optional[str] = Field(None, description="Action details")


class ComplianceStats(BaseModel):
    """Compliance statistics"""
    total_reports_generated: int = Field(default=0, description="Total reports generated")
    total_briefings_generated: int = Field(default=0, description="Total briefings generated")
    average_compliance_score: float = Field(default=0.0, description="Average compliance score")
    frameworks_monitored: int = Field(default=0, description="Number of frameworks monitored")
    active_controls: int = Field(default=0, description="Number of active controls")

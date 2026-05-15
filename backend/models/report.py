"""
PHANTOM MIND v4.0 - Report Models
Pydantic models for PDF report generation
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class Finding(BaseModel):
    """Individual security finding"""
    finding_id: str = Field(description="Unique finding ID")
    technique_id: str = Field(description="MITRE Technique ID")
    technique_name: str = Field(description="MITRE Technique name")
    severity: str = Field(description="CRITICAL/HIGH/MEDIUM/LOW/INFO")
    description: str = Field(description="What was detected")
    evidence: str = Field(description="Evidence/timestamps")
    tactic: str = Field(description="MITRE Tactic")
    recommendation: str = Field(description="Remediation steps")
    cvss_score: Optional[float] = Field(None, description="CVSS score 0-10")


class RiskRating(BaseModel):
    """Overall risk rating"""
    overall_rating: str = Field(description="Critical/High/Medium/Low/Info")
    overall_score: float = Field(description="Risk score 0-10")
    findings_count: Dict[str, int] = Field(description="Count per severity")
    risk_factors: List[str] = Field(description="Key risk factors identified")


class TechnicalReport(BaseModel):
    """Full technical penetration test report"""
    report_id: str = Field(description="Unique report ID")
    session_id: str = Field(description="Attack session ID")
    tenant_id: str = Field(description="Tenant ID")
    generated_at: str = Field(description="Generation timestamp")
    engagement_scope: str = Field(description="Scope and methodology")
    executive_summary: str = Field(description="Non-technical summary")
    attack_timeline: List[Dict[str, Any]] = Field(description="Chronological events")
    findings: List[Finding] = Field(description="Security findings")
    mitre_coverage: Dict[str, Any] = Field(description="MITRE ATT&CK coverage map")
    risk_rating: RiskRating = Field(description="Overall risk rating")
    remediation_recommendations: List[str] = Field(description="Remediation steps")
    raw_iocs: List[str] = Field(description="Raw IOCs")
    evidence: List[str] = Field(description="Evidence references")


class RemediationPlan(BaseModel):
    """Prioritized remediation plan"""
    plan_id: str = Field(description="Plan ID")
    report_id: str = Field(description="Associated report")
    items: List[Dict[str, Any]] = Field(description="Remediation items")
    total_effort_hours: float = Field(description="Total estimated effort")
    priority_order: List[str] = Field(description="Priority ordered item IDs")


class ExecutiveSummary(BaseModel):
    """Executive summary for C-suite"""
    report_id: str = Field(description="Report ID")
    generated_at: str = Field(description="Generation timestamp")
    summary: str = Field(description="Plain English summary")
    business_risk: str = Field(description="Business risk assessment")
    top_recommendations: List[str] = Field(description="Top 3 recommendations")
    key_metrics: Dict[str, Any] = Field(description="Key metrics")

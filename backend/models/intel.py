"""
PHANTOM MIND v5.0 - Threat Intelligence Models
Pydantic v2 models for threat intelligence data
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional, Dict, Any


class CVE(BaseModel):
    """NVD CVE entry"""
    cve_id: str = Field(..., description="CVE identifier")
    description: str = Field(..., description="CVE description")
    severity: str = Field(..., description="Severity level")
    cvss_score: float = Field(..., ge=0.0, le=10.0, description="CVSS score")
    published_date: str = Field(..., description="Publication date")
    references: List[str] = Field(default_factory=list, description="Reference URLs")
    affected_products: List[str] = Field(default_factory=list, description="Affected products")


class ThreatActor(BaseModel):
    """Threat actor profile"""
    actor_id: str = Field(..., description="Actor identifier")
    name: str = Field(..., description="Actor name")
    aliases: List[str] = Field(default_factory=list, description="Alternative names")
    description: str = Field(..., description="Actor description")
    motivation: str = Field(..., description="Primary motivation")
    sophistication: str = Field(..., description="Sophistication level")
    techniques: List[str] = Field(default_factory=list, description="MITRE techniques used")
    first_seen: str = Field(..., description="First seen date")
    last_seen: str = Field(..., description="Last seen date")
    countries: List[str] = Field(default_factory=list, description="Countries of operation")


class CISAKEV(BaseModel):
    """CISA Known Exploited Vulnerabilities entry"""
    cve_id: str = Field(..., description="CVE identifier")
    vendor: str = Field(..., description="Vendor name")
    product: str = Field(..., description="Product name")
    vulnerability_name: str = Field(..., description="Vulnerability name")
    date_added: str = Field(..., description="Date added to KEV")
    due_date: str = Field(..., description="Patching due date")
    short_description: str = Field(..., description="Short description")


class IntelFeed(BaseModel):
    """Aggregated threat intelligence feed"""
    feed_id: str = Field(..., description="Feed identifier")
    generated_at: str = Field(..., description="Generation timestamp")
    cves: List[CVE] = Field(default_factory=list, description="CVE entries")
    threat_actors: List[ThreatActor] = Field(default_factory=list, description="Threat actors")
    cisa_kev: List[CISAKEV] = Field(default_factory=list, description="CISA KEV entries")
    high_priority_cves: List[str] = Field(default_factory=list, description="High priority CVE IDs")
    correlated_techniques: Dict[str, List[str]] = Field(default_factory=dict, description="CVE to technique mapping")


class IntelSearchRequest(BaseModel):
    """Search request for threat intelligence"""
    query: str = Field(..., description="Search query")
    search_type: str = Field(default="cve", description="Search type: cve, actor, kev")
    limit: int = Field(default=50, ge=1, le=500, description="Result limit")


class IntelCorrelation(BaseModel):
    """Correlation result between threats and internal detections"""
    correlation_id: str = Field(..., description="Correlation identifier")
    session_id: str = Field(..., description="Session ID")
    matched_cves: List[str] = Field(default_factory=list, description="Matched CVEs")
    matched_actors: List[str] = Field(default_factory=list, description="Matched threat actors")
    risk_score: float = Field(..., ge=0.0, le=10.0, description="Overall risk score")
    recommendations: List[str] = Field(default_factory=list, description="Remediation recommendations")

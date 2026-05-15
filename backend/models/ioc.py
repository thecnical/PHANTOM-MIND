"""
PHANTOM MIND v3.0 - IOC Models
Indicator of Compromise Pydantic models (STIX 2.1 compatible)
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class STIXObject(BaseModel):
    """Base STIX object"""
    id: str = Field(description="STIX object ID")
    type: str = Field(description="STIX object type")
    created: str = Field(description="Creation timestamp")
    modified: str = Field(description="Last modified timestamp")


class Indicator(STIXObject):
    """STIX 2.1 Indicator object"""
    pattern: str = Field(description="STIX pattern")
    pattern_type: str = Field(default="stix", description="Pattern type")
    valid_from: str = Field(description="Valid from timestamp")
    valid_until: Optional[str] = Field(None, description="Valid until timestamp")
    labels: List[str] = Field(default_factory=list, description="STIX labels")
    confidence: Optional[int] = Field(None, description="Confidence score 0-100")
    name: Optional[str] = Field(None, description="Indicator name")
    description: Optional[str] = Field(None, description="Indicator description")
    
    # PHANTOM MIND specific fields
    ip_address: Optional[str] = Field(None, description="Attacker IP address")
    user_agent: Optional[str] = Field(None, description="User agent string")
    timing_hash: Optional[str] = Field(None, description="Timing profile hash")
    tool_guess: Optional[str] = Field(None, description="Identified tool")
    threat_score: Optional[float] = Field(None, description="Threat score 0.0-1.0")
    kill_chain_phase: Optional[str] = Field(None, description="Kill chain phase")
    attacker_id: Optional[str] = Field(None, description="Associated attacker ID")


class Malware(STIXObject):
    """STIX 2.1 Malware object"""
    name: str = Field(description="Malware name")
    description: Optional[str] = Field(None, description="Malware description")
    malware_types: List[str] = Field(default_factory=list, description="Malware types")
    is_family: bool = Field(default=False, description="Whether this is a malware family")


class AttackPattern(STIXObject):
    """STIX 2.1 Attack Pattern object"""
    name: str = Field(description="Attack pattern name")
    description: Optional[str] = Field(None, description="Attack pattern description")
    kill_chain_phases: List[Dict[str, str]] = Field(default_factory=list, description="Kill chain phases")


class Identity(STIXObject):
    """STIX 2.1 Identity object"""
    name: str = Field(description="Identity name")
    identity_class: str = Field(description="Identity class (individual, organization, etc.)")
    sectors: List[str] = Field(default_factory=list, description="Sectors")
    contact_information: Optional[str] = Field(None, description="Contact information")


class Relationship(STIXObject):
    """STIX 2.1 Relationship object"""
    relationship_type: str = Field(description="Type of relationship")
    source_ref: str = Field(description="Source object reference")
    target_ref: str = Field(description="Target object reference")
    description: Optional[str] = Field(None, description="Relationship description")


class IOCBundle(BaseModel):
    """STIX 2.1 Bundle containing multiple objects"""
    id: str = Field(description="Bundle ID")
    type: str = Field(default="bundle", description="STIX type")
    objects: List[STIXObject] = Field(description="List of STIX objects")
    
    def to_stix_json(self) -> dict:
        """Export to STIX 2.1 JSON format"""
        return self.model_dump()

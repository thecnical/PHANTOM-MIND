"""
PHANTOM MIND v4.0 - MITRE ATT&CK API Routes
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from datetime import datetime
from loguru import logger

from models.mitre import MitreTechnique, TacticChain, Mitigation, CoverageReport, AttackNavigatorLayer


router = APIRouter(prefix="/api/mitre", tags=["mitre"])


# In-memory storage (in production, use database)
session_mappings: dict = {}


@router.get("/session/{session_id}", response_model=TacticChain)
async def get_session_tactics(session_id: str):
    """Get MITRE tactic chain for a session"""
    if session_id not in session_mappings:
        raise HTTPException(status_code=404, detail="Session not found")
    
    from engines.mitre_mapper import MitreMapper
    mapper = MitreMapper(None)
    mapper.session_mappings = session_mappings
    
    tactic_chain = await mapper.map_session_to_tactics(session_id)
    return tactic_chain


@router.get("/navigator/{session_id}")
async def get_navigator_layer(session_id: str):
    """Get ATT&CK Navigator JSON layer for a session"""
    if session_id not in session_mappings:
        raise HTTPException(status_code=404, detail="Session not found")
    
    from engines.mitre_mapper import MitreMapper
    mapper = MitreMapper(None)
    mapper.session_mappings = session_mappings
    
    layer = mapper.generate_attack_navigator_layer(session_id)
    return layer.model_dump()


@router.get("/mitigations/{session_id}", response_model=List[Mitigation])
async def get_mitigations(session_id: str):
    """Get suggested mitigations for a session"""
    if session_id not in session_mappings:
        raise HTTPException(status_code=404, detail="Session not found")
    
    technique_ids = [t.technique_id for t in session_mappings[session_id]]
    
    from engines.mitre_mapper import MitreMapper
    mapper = MitreMapper(None)
    
    mitigations = mapper.suggest_mitigations(technique_ids)
    return mitigations


@router.get("/coverage/{session_id}", response_model=CoverageReport)
async def get_coverage_report(session_id: str):
    """Get MITRE ATT&CK coverage report for a session"""
    if session_id not in session_mappings:
        raise HTTPException(status_code=404, detail="Session not found")
    
    from engines.mitre_mapper import MitreMapper
    mapper = MitreMapper(None)
    mapper.session_mappings = session_mappings
    
    report = mapper.calculate_coverage_score(session_id)
    return report


@router.get("/techniques", response_model=List[MitreTechnique])
async def get_all_techniques(
    session_id: Optional[str] = Query(None, description="Filter by session"),
    tactic: Optional[str] = Query(None, description="Filter by tactic")
):
    """Get all mapped techniques with optional filters"""
    techniques = []
    
    if session_id:
        if session_id in session_mappings:
            techniques = session_mappings[session_id]
    else:
        for session_techs in session_mappings.values():
            techniques.extend(session_techs)
    
    if tactic:
        techniques = [t for t in techniques if t.tactic == tactic]
    
    return techniques

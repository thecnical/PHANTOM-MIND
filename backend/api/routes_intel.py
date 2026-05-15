"""
PHANTOM MIND v5.0 - Threat Intelligence API Routes
REST API endpoints for threat intelligence operations
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from loguru import logger

from models.intel import CVE, ThreatActor, CISAKEV, IntelFeed, IntelSearchRequest, IntelCorrelation
from engines.threat_intel import ThreatIntelligenceEngine
from config import Config

router = APIRouter(prefix="/api/intel", tags=["threat-intelligence"])

# Global engine instance (initialized in main.py)
intel_engine: Optional[ThreatIntelligenceEngine] = None


def get_intel_engine() -> ThreatIntelligenceEngine:
    """Dependency injection for threat intelligence engine"""
    global intel_engine
    if intel_engine is None:
        raise HTTPException(status_code=503, detail="Threat Intelligence Engine not initialized")
    return intel_engine


@router.get("/feed", response_model=IntelFeed)
async def get_intel_feed(engine: ThreatIntelligenceEngine = Depends(get_intel_engine)):
    """Get aggregated threat intelligence feed"""
    try:
        feed = await engine.get_intel_feed()
        return feed
    except Exception as e:
        logger.error(f"Error getting intel feed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cves", response_model=List[CVE])
async def get_cves(
    limit: int = Query(50, ge=1, le=500),
    engine: ThreatIntelligenceEngine = Depends(get_intel_engine)
):
    """Get recent CVEs from NVD"""
    try:
        cves = await engine.fetch_recent_cves(limit=limit)
        return cves
    except Exception as e:
        logger.error(f"Error fetching CVEs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cisa-kev", response_model=List[CISAKEV])
async def get_cisa_kev(engine: ThreatIntelligenceEngine = Depends(get_intel_engine)):
    """Get CISA Known Exploited Vulnerabilities"""
    try:
        kev = await engine.fetch_cisa_kev()
        return kev
    except Exception as e:
        logger.error(f"Error fetching CISA KEV: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/actors", response_model=List[ThreatActor])
async def get_threat_actors(engine: ThreatIntelligenceEngine = Depends(get_intel_engine)):
    """Get threat actor profiles"""
    try:
        actors = await engine.fetch_threat_actors()
        return actors
    except Exception as e:
        logger.error(f"Error fetching threat actors: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search", response_model=List)
async def search_intel(
    request: IntelSearchRequest,
    engine: ThreatIntelligenceEngine = Depends(get_intel_engine)
):
    """Search threat intelligence"""
    try:
        results = await engine.search_intel(
            query=request.query,
            search_type=request.search_type,
            limit=request.limit
        )
        return results
    except Exception as e:
        logger.error(f"Error searching intel: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/correlate/{session_id}", response_model=IntelCorrelation)
async def correlate_session(
    session_id: str,
    detected_techniques: List[str],
    engine: ThreatIntelligenceEngine = Depends(get_intel_engine)
):
    """Correlate threat intelligence with session detections"""
    try:
        correlation = await engine.correlate_with_session(session_id, detected_techniques)
        return correlation
    except Exception as e:
        logger.error(f"Error correlating session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics")
async def get_intel_metrics(engine: ThreatIntelligenceEngine = Depends(get_intel_engine)):
    """Get threat intelligence system metrics"""
    try:
        metrics = await engine.get_system_metrics()
        return metrics
    except Exception as e:
        logger.error(f"Error getting intel metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/high-priority")
async def get_high_priority_cves(engine: ThreatIntelligenceEngine = Depends(get_intel_engine)):
    """Get high-priority CVEs (CVSS >= 9.0 or in CISA KEV)"""
    try:
        feed = await engine.get_intel_feed()
        return {
            "high_priority_cves": feed.high_priority_cves,
            "count": len(feed.high_priority_cves)
        }
    except Exception as e:
        logger.error(f"Error getting high priority CVEs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

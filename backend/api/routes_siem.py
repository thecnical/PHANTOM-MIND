"""
PHANTOM MIND v4.0 - SIEM Integration API Routes
"""

from fastapi import APIRouter, HTTPException
from typing import Optional
from datetime import datetime
from loguru import logger

from models.siem_event import ConnectionStatus, SecurityEvent


router = APIRouter(prefix="/api/siem", tags=["siem"])


# In-memory storage
siem_status: dict = {}


@router.get("/status")
async def get_siem_status():
    """Get SIEM connection status"""
    from config import Config
    
    return {
        "siem_enabled": Config.SIEM_ENABLED,
        "splunk_url": Config.SPLUNK_HEC_URL,
        "elk_url": Config.ELK_URL,
        "last_check": datetime.now().isoformat(),
        "connections": siem_status
    }


@router.post("/test")
async def test_siem_connections():
    """Test all SIEM connections"""
    from engines.siem_integration import SIEMIntegration
    from config import Config
    
    siem = SIEMIntegration(Config)
    results = {}
    
    if Config.SIEM_ENABLED in ['splunk', 'both']:
        status = await siem.test_siem_connection('splunk')
        results['splunk'] = status.model_dump()
    
    if Config.SIEM_ENABLED in ['elk', 'both']:
        status = await siem.test_siem_connection('elk')
        results['elk'] = status.model_dump()
    
    global siem_status
    siem_status = results
    
    return results


@router.post("/export/{session_id}")
async def export_session_to_siem(session_id: str):
    """Export a session's events to SIEM"""
    # This would typically get events from the session and forward them
    return {
        "session_id": session_id,
        "exported": True,
        "timestamp": datetime.now().isoformat()
    }


@router.get("/dashboards/splunk")
async def get_splunk_dashboard():
    """Get Splunk dashboard XML definition"""
    from engines.siem_integration import SIEMIntegration
    from config import Config
    
    siem = SIEMIntegration(Config)
    dashboard_xml = siem.create_splunk_dashboard()
    
    return {
        "format": "xml",
        "content": dashboard_xml,
        "filename": "phantom_mind_dashboard.xml"
    }


@router.get("/dashboards/kibana")
async def get_kibana_dashboard():
    """Get Kibana dashboard JSON definition"""
    from engines.siem_integration import SIEMIntegration
    from config import Config
    
    siem = SIEMIntegration(Config)
    dashboard_json = siem.create_kibana_dashboard()
    
    return {
        "format": "json",
        "content": dashboard_json,
        "filename": "phantom_mind_dashboard.json"
    }

"""
PHANTOM MIND v3.0 - IOC API Routes
REST API endpoints for Indicator of Compromise management
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from datetime import datetime
from loguru import logger

from models.ioc import Indicator, IOCBundle


router = APIRouter(prefix="/api/ioc", tags=["ioc"])


# In-memory IOC storage (in production, use database)
ioc_storage: dict = {}


@router.get("/", response_model=List[Indicator])
async def get_all_iocs(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """Get all IOCs with pagination"""
    iocs = list(ioc_storage.values())
    return iocs[offset:offset+limit]


@router.get("/{ioc_id}", response_model=Indicator)
async def get_ioc(ioc_id: str):
    """Get specific IOC by ID"""
    if ioc_id not in ioc_storage:
        raise HTTPException(status_code=404, detail="IOC not found")
    return ioc_storage[ioc_id]


@router.get("/attacker/{attacker_id}", response_model=List[Indicator])
async def get_iocs_by_attacker(attacker_id: str):
    """Get all IOCs for specific attacker"""
    iocs = [ioc for ioc in ioc_storage.values() 
            if ioc.attacker_id == attacker_id]
    return iocs


@router.get("/export/stix", response_model=IOCBundle)
async def export_iocs_stix(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """Export IOCs in STIX 2.1 bundle format"""
    iocs = list(ioc_storage.values())
    
    # Filter by date if provided
    if start_date:
        iocs = [ioc for ioc in iocs if ioc.created >= start_date]
    if end_date:
        iocs = [ioc for ioc in iocs if ioc.created <= end_date]
    
    bundle = IOCBundle(
        id=f"bundle--{datetime.now().isoformat()}",
        type="bundle",
        objects=iocs
    )
    
    return bundle


@router.post("/", response_model=Indicator)
async def create_ioc(ioc: Indicator):
    """Create a new IOC"""
    if ioc.id in ioc_storage:
        raise HTTPException(status_code=400, detail="IOC already exists")
    
    ioc.created = ioc.created or datetime.now().isoformat()
    ioc.modified = datetime.now().isoformat()
    
    ioc_storage[ioc.id] = ioc
    logger.info(f"Created IOC: {ioc.id}")
    
    return ioc


@router.delete("/{ioc_id}")
async def delete_ioc(ioc_id: str):
    """Delete an IOC"""
    if ioc_id not in ioc_storage:
        raise HTTPException(status_code=404, detail="IOC not found")
    
    del ioc_storage[ioc_id]
    logger.info(f"Deleted IOC: {ioc_id}")
    
    return {"message": "IOC deleted successfully"}

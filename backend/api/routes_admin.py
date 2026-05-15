"""
PHANTOM MIND v4.0 - Admin API Routes
Admin panel API for tenant management
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from datetime import datetime
from loguru import logger

from models.tenant import Tenant, TenantStats


router = APIRouter(prefix="/api/admin", tags=["admin"])


def admin_required(tenant_id: str):
    """Check if tenant is admin"""
    # In production, check admin role in database
    return tenant_id == "admin"


@router.get("/tenants", response_model=List[dict])
async def list_all_tenants():
    """List all tenants (admin only)"""
    from engines.tenant_manager import TenantManager
    from config import Config
    
    tenant_manager = TenantManager(Config)
    tenants = tenant_manager.get_all_tenants()
    
    return [
        {
            "tenant_id": t.tenant_id,
            "name": t.name,
            "email": t.email,
            "plan": t.plan,
            "is_active": t.is_active,
            "created_at": t.created_at,
            "last_active": t.last_active
        }
        for t in tenants
    ]


@router.get("/tenants/{tenant_id}")
async def get_tenant_details(tenant_id: str):
    """Get detailed tenant info"""
    from engines.tenant_manager import TenantManager
    from config import Config
    
    tenant_manager = TenantManager(Config)
    tenant = tenant_manager.get_tenant_by_id(tenant_id)
    
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    
    return {
        "tenant_id": tenant.tenant_id,
        "name": tenant.name,
        "email": tenant.email,
        "plan": tenant.plan,
        "is_active": tenant.is_active,
        "rate_limit": tenant.rate_limit_per_minute,
        "storage_limit_mb": tenant.storage_limit_mb,
        "max_attackers": tenant.max_attackers,
        "feature_flags": tenant.feature_flags,
        "created_at": tenant.created_at,
        "last_active": tenant.last_active
    }


@router.get("/tenants/{tenant_id}/stats", response_model=TenantStats)
async def get_tenant_statistics(tenant_id: str):
    """Get tenant statistics"""
    from engines.tenant_manager import TenantManager
    from config import Config
    
    tenant_manager = TenantManager(Config)
    
    try:
        stats = tenant_manager.get_tenant_stats(tenant_id)
        return stats
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/tenants/{tenant_id}/suspend")
async def suspend_tenant(tenant_id: str):
    """Suspend a tenant"""
    from engines.tenant_manager import TenantManager
    from config import Config
    
    tenant_manager = TenantManager(Config)
    
    if tenant_manager.suspend_tenant(tenant_id):
        return {"message": "Tenant suspended", "tenant_id": tenant_id}
    
    raise HTTPException(status_code=404, detail="Tenant not found")


@router.post("/tenants/{tenant_id}/activate")
async def activate_tenant(tenant_id: str):
    """Activate a tenant"""
    from engines.tenant_manager import TenantManager
    from config import Config
    
    tenant_manager = TenantManager(Config)
    
    if tenant_manager.activate_tenant(tenant_id):
        return {"message": "Tenant activated", "tenant_id": tenant_id}
    
    raise HTTPException(status_code=404, detail="Tenant not found")


@router.delete("/tenants/{tenant_id}")
async def delete_tenant(tenant_id: str):
    """Delete a tenant"""
    from engines.tenant_manager import TenantManager
    from config import Config
    
    tenant_manager = TenantManager(Config)
    
    if tenant_manager.delete_tenant(tenant_id):
        return {"message": "Tenant deleted", "tenant_id": tenant_id}
    
    raise HTTPException(status_code=404, detail="Tenant not found")

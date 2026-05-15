"""
PHANTOM MIND v4.0 - Tenant Manager
Multi-tenant system with complete data isolation and PostgreSQL persistence
"""

import asyncio
import uuid
import secrets
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext

from config import Config
from models.tenant import Tenant, TenantStats
from db.database import Database
from db.orm_models import TenantORM, TenantStatsORM


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class TenantManager:
    """
    Manages multiple tenants with complete data isolation
    PostgreSQL persistence with row-level security
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.db: Optional[Database] = None
        self.system_metrics = {
            'total_tenants': 0,
            'active_tenants': 0,
            'api_calls_today': 0
        }
        self._cache: Dict[str, Tenant] = {}  # Runtime cache
        
    async def start(self):
        """Initialize tenant manager with database connection"""
        logger.info("Starting Tenant Manager v4.0")
        
        # Initialize database connection
        self.db = Database(self.config)
        if await self.db.connect():
            await self.db.create_tables()
            logger.info("Database tables created/verified")
        
        # Create default admin tenant if none exists
        async with self.db.get_session() as session:
            result = await session.execute(
                select(TenantORM).where(TenantORM.email == self.config.ADMIN_EMAIL)
            )
            admin_tenant_orm = result.scalar_one_or_none()
            
            if not admin_tenant_orm:
                admin_tenant = await self._create_tenant_in_db(
                    name="System Admin",
                    email=self.config.ADMIN_EMAIL,
                    password=self.config.ADMIN_PASSWORD,
                    plan="enterprise"
                )
                admin_tenant.api_key = "admin-master-key"
                await self._update_tenant_in_db(admin_tenant)
                logger.info(f"Created admin tenant: {admin_tenant.tenant_id}")
        
        # Load system metrics
        await self._refresh_system_metrics()
        
        self.running = True
        logger.info("Tenant Manager started with PostgreSQL persistence")
    
    async def stop(self):
        """Stop tenant manager and disconnect database"""
        logger.info("Stopping Tenant Manager")
        self.running = False
        if self.db:
            await self.db.disconnect()
        logger.info("Tenant Manager stopped")
    
    async def _create_tenant_in_db(self, name: str, email: str, password: str, plan: str = "starter") -> Tenant:
        """Create tenant in PostgreSQL database"""
        tenant_id = str(uuid.uuid4())
        api_key = f"pm_{secrets.token_urlsafe(32)}"
        hashed_password = pwd_context.hash(password) if password else None
        
        # Plan limits
        plan_limits = {
            'starter': {
                'rate_limit': 60,
                'storage_mb': 1000,
                'max_attackers': 5,
                'features': {
                    'basic_detection': True,
                    'mitre_mapping': True,
                    'siem_integration': False,
                    'report_generator': False,
                    'multi_tenant': False
                }
            },
            'pro': {
                'rate_limit': 300,
                'storage_mb': 10000,
                'max_attackers': 50,
                'features': {
                    'basic_detection': True,
                    'mitre_mapping': True,
                    'siem_integration': True,
                    'report_generator': True,
                    'multi_tenant': False
                }
            },
            'enterprise': {
                'rate_limit': 1000,
                'storage_mb': 100000,
                'max_attackers': -1,
                'features': {
                    'basic_detection': True,
                    'mitre_mapping': True,
                    'siem_integration': True,
                    'report_generator': True,
                    'multi_tenant': True
                }
            }
        }
        
        limits = plan_limits.get(plan, plan_limits['starter'])
        
        tenant_orm = TenantORM(
            id=tenant_id,
            name=name,
            email=email,
            plan=plan,
            api_key=api_key,
            hashed_password=hashed_password,
            is_active=True,
            created_at=datetime.utcnow(),
            last_active=datetime.utcnow(),
            rate_limit_per_minute=limits['rate_limit'],
            storage_limit_mb=limits['storage_mb'],
            max_attackers=limits['max_attackers'],
            feature_flags=limits['features']
        )
        
        # Create stats row
        stats_orm = TenantStatsORM(
            tenant_id=tenant_id,
            active_sessions=0,
            total_attacks_detected=0,
            storage_used_mb=0.0,
            api_calls_this_month=0,
            rate_limit_remaining=limits['rate_limit'],
            top_techniques=[],
            last_updated=datetime.utcnow()
        )
        
        async with self.db.get_session() as session:
            session.add(tenant_orm)
            session.add(stats_orm)
            await session.commit()
        
        tenant = Tenant(
            tenant_id=tenant_id,
            name=name,
            email=email,
            plan=plan,
            api_key=api_key,
            created_at=datetime.utcnow().isoformat(),
            last_active=datetime.utcnow().isoformat(),
            is_active=True,
            feature_flags=limits['features'],
            rate_limit_per_minute=limits['rate_limit'],
            storage_limit_mb=limits['storage_mb'],
            max_attackers=limits['max_attackers']
        )
        
        self._cache[tenant_id] = tenant
        logger.info(f"Created tenant {tenant_id} ({name}) with plan {plan}")
        return tenant
    
    async def _update_tenant_in_db(self, tenant: Tenant):
        """Update tenant in database"""
        async with self.db.get_session() as session:
            result = await session.execute(
                select(TenantORM).where(TenantORM.id == tenant.tenant_id)
            )
            tenant_orm = result.scalar_one_or_none()
            
            if tenant_orm:
                tenant_orm.last_active = datetime.utcnow()
                tenant_orm.is_active = tenant.is_active
                tenant_orm.api_key = tenant.api_key
                tenant_orm.feature_flags = tenant.feature_flags
                await session.commit()
    
    async def create_tenant(self, name: str, email: str, password: str, plan: str = "starter") -> Tenant:
        """Create new tenant account"""
        return await self._create_tenant_in_db(name, email, password, plan)
    
    async def authenticate_tenant(self, api_key: str) -> Optional[Tenant]:
        """Validate API key and return tenant"""
        async with self.db.get_session() as session:
            result = await session.execute(
                select(TenantORM).where(TenantORM.api_key == api_key)
            )
            tenant_orm = result.scalar_one_or_none()
            
            if not tenant_orm or not tenant_orm.is_active:
                logger.warning(f"Invalid API key or inactive tenant")
                return None
            
            # Update last active
            tenant_orm.last_active = datetime.utcnow()
            await session.commit()
            
            tenant = Tenant(
                tenant_id=tenant_orm.id,
                name=tenant_orm.name,
                email=tenant_orm.email,
                plan=tenant_orm.plan,
                api_key=tenant_orm.api_key,
                created_at=tenant_orm.created_at.isoformat(),
                last_active=tenant_orm.last_active.isoformat(),
                is_active=tenant_orm.is_active,
                feature_flags=tenant_orm.feature_flags,
                rate_limit_per_minute=tenant_orm.rate_limit_per_minute,
                storage_limit_mb=tenant_orm.storage_limit_mb,
                max_attackers=tenant_orm.max_attackers
            )
            
            self._cache[tenant.tenant_id] = tenant
            return tenant
    
    async def authenticate_with_password(self, email: str, password: str) -> Optional[Tenant]:
        """Authenticate tenant with email and password (for JWT login)"""
        async with self.db.get_session() as session:
            result = await session.execute(
                select(TenantORM).where(TenantORM.email == email)
            )
            tenant_orm = result.scalar_one_or_none()
            
            if not tenant_orm or not tenant_orm.is_active:
                return None
            
            if not pwd_context.verify(password, tenant_orm.hashed_password):
                logger.warning(f"Failed password attempt for {email}")
                return None
            
            # Update last active
            tenant_orm.last_active = datetime.utcnow()
            await session.commit()
            
            tenant = Tenant(
                tenant_id=tenant_orm.id,
                name=tenant_orm.name,
                email=tenant_orm.email,
                plan=tenant_orm.plan,
                api_key=tenant_orm.api_key,
                created_at=tenant_orm.created_at.isoformat(),
                last_active=tenant_orm.last_active.isoformat(),
                is_active=tenant_orm.is_active,
                feature_flags=tenant_orm.feature_flags,
                rate_limit_per_minute=tenant_orm.rate_limit_per_minute,
                storage_limit_mb=tenant_orm.storage_limit_mb,
                max_attackers=tenant_orm.max_attackers
            )
            
            self._cache[tenant.tenant_id] = tenant
            return tenant
    
    async def get_tenant_by_id(self, tenant_id: str) -> Optional[Tenant]:
        """Get tenant by ID from database"""
        if tenant_id in self._cache:
            return self._cache[tenant_id]
        
        async with self.db.get_session() as session:
            result = await session.execute(
                select(TenantORM).where(TenantORM.id == tenant_id)
            )
            tenant_orm = result.scalar_one_or_none()
            
            if not tenant_orm:
                return None
            
            tenant = Tenant(
                tenant_id=tenant_orm.id,
                name=tenant_orm.name,
                email=tenant_orm.email,
                plan=tenant_orm.plan,
                api_key=tenant_orm.api_key,
                created_at=tenant_orm.created_at.isoformat(),
                last_active=tenant_orm.last_active.isoformat(),
                is_active=tenant_orm.is_active,
                feature_flags=tenant_orm.feature_flags,
                rate_limit_per_minute=tenant_orm.rate_limit_per_minute,
                storage_limit_mb=tenant_orm.storage_limit_mb,
                max_attackers=tenant_orm.max_attackers
            )
            
            self._cache[tenant_id] = tenant
            return tenant
    
    async def get_all_tenants(self) -> List[Tenant]:
        """Get all tenants from database (admin only)"""
        async with self.db.get_session() as session:
            result = await session.execute(select(TenantORM))
            tenant_orms = result.scalars().all()
            
            return [
                Tenant(
                    tenant_id=t.id,
                    name=t.name,
                    email=t.email,
                    plan=t.plan,
                    api_key=t.api_key,
                    created_at=t.created_at.isoformat(),
                    last_active=t.last_active.isoformat(),
                    is_active=t.is_active,
                    feature_flags=t.feature_flags,
                    rate_limit_per_minute=t.rate_limit_per_minute,
                    storage_limit_mb=t.storage_limit_mb,
                    max_attackers=t.max_attackers
                )
                for t in tenant_orms
            ]
    
    def isolate_attacker_data(self, attacker_id: str, tenant_id: str) -> str:
        """
        Namespaced attacker data key for Redis
        Format: t:{tenant_id}:attacker:{attacker_id}
        """
        return f"t:{tenant_id}:attacker:{attacker_id}"
    
    async def get_tenant_stats(self, tenant_id: str) -> TenantStats:
        """Get tenant usage statistics from database"""
        async with self.db.get_session() as session:
            result = await session.execute(
                select(TenantStatsORM).where(TenantStatsORM.tenant_id == tenant_id)
            )
            stats_orm = result.scalar_one_or_none()
            
            if not stats_orm:
                raise ValueError(f"Tenant {tenant_id} not found")
            
            return TenantStats(
                tenant_id=stats_orm.tenant_id,
                active_sessions=stats_orm.active_sessions,
                total_attacks_detected=stats_orm.total_attacks_detected,
                storage_used_mb=stats_orm.storage_used_mb,
                api_calls_this_month=stats_orm.api_calls_this_month,
                rate_limit_remaining=stats_orm.rate_limit_remaining,
                top_techniques=stats_orm.top_techniques,
                last_updated=stats_orm.last_updated.isoformat()
            )
    
    async def update_tenant_stats(self, tenant_id: str, **updates):
        """Update tenant statistics in database"""
        async with self.db.get_session() as session:
            result = await session.execute(
                select(TenantStatsORM).where(TenantStatsORM.tenant_id == tenant_id)
            )
            stats_orm = result.scalar_one_or_none()
            
            if stats_orm:
                for key, value in updates.items():
                    if hasattr(stats_orm, key):
                        setattr(stats_orm, key, value)
                stats_orm.last_updated = datetime.utcnow()
                await session.commit()
    
    async def enforce_plan_limits(self, tenant_id: str, action: str) -> bool:
        """
        Check if action is allowed under current plan
        """
        tenant = await self.get_tenant_by_id(tenant_id)
        if not tenant:
            return False
        
        # Check feature flags
        if action in tenant.feature_flags:
            return tenant.feature_flags[action]
        
        # Check rate limit
        if action == 'api_call':
            stats = await self.get_tenant_stats(tenant_id)
            return stats.rate_limit_remaining > 0
        
        return True
    
    async def suspend_tenant(self, tenant_id: str) -> bool:
        """Suspend a tenant account in database"""
        async with self.db.get_session() as session:
            result = await session.execute(
                select(TenantORM).where(TenantORM.id == tenant_id)
            )
            tenant_orm = result.scalar_one_or_none()
            
            if not tenant_orm:
                return False
            
            tenant_orm.is_active = False
            await session.commit()
            
            if tenant_id in self._cache:
                del self._cache[tenant_id]
            
            logger.info(f"Suspended tenant {tenant_id}")
            return True
    
    async def activate_tenant(self, tenant_id: str) -> bool:
        """Activate a tenant account in database"""
        async with self.db.get_session() as session:
            result = await session.execute(
                select(TenantORM).where(TenantORM.id == tenant_id)
            )
            tenant_orm = result.scalar_one_or_none()
            
            if not tenant_orm:
                return False
            
            tenant_orm.is_active = True
            await session.commit()
            
            logger.info(f"Activated tenant {tenant_id}")
            return True
    
    async def delete_tenant(self, tenant_id: str) -> bool:
        """Delete a tenant account from database"""
        async with self.db.get_session() as session:
            result = await session.execute(
                select(TenantORM).where(TenantORM.id == tenant_id)
            )
            tenant_orm = result.scalar_one_or_none()
            
            if not tenant_orm:
                return False
            
            # Cascade delete will handle related records
            await session.delete(tenant_orm)
            await session.commit()
            
            if tenant_id in self._cache:
                del self._cache[tenant_id]
            
            logger.info(f"Deleted tenant {tenant_id}")
            return True
    
    async def _refresh_system_metrics(self):
        """Refresh system metrics from database"""
        async with self.db.get_session() as session:
            result = await session.execute(select(TenantORM))
            tenant_orms = result.scalars().all()
            
            self.system_metrics['total_tenants'] = len(tenant_orms)
            self.system_metrics['active_tenants'] = sum(1 for t in tenant_orms if t.is_active)
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        await self._refresh_system_metrics()
        return self.system_metrics.copy()

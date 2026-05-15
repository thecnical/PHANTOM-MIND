"""
PHANTOM MIND v4.0 - Tenant Isolation Middleware
Enforces tenant isolation on every request
"""

from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Optional
from loguru import logger


class TenantIsolationMiddleware(BaseHTTPMiddleware):
    """
    Middleware that enforces tenant isolation on every request.
    Extracts tenant from API key or JWT, validates access,
    and injects tenant context into request state.
    """
    
    def __init__(self, app, tenant_manager=None):
        super().__init__(app)
        self.tenant_manager = tenant_manager
    
    async def dispatch(self, request: Request, call_next):
        # Skip auth for public endpoints
        public_paths = [
            '/api/auth/login',
            '/api/auth/register',
            '/api/auth/refresh',
            '/health',
            '/',
            '/docs',
            '/openapi.json'
        ]
        
        path = request.url.path
        if any(path.startswith(p) for p in public_paths):
            return await call_next(request)
        
        # Extract API key from header
        api_key = request.headers.get('X-API-Key')
        
        # Or extract JWT token from Authorization header
        auth_header = request.headers.get('Authorization')
        jwt_token = None
        if auth_header and auth_header.startswith('Bearer '):
            jwt_token = auth_header.replace('Bearer ', '')
        
        # Validate tenant
        tenant = None
        if api_key and self.tenant_manager:
            tenant = self.tenant_manager.authenticate_tenant(api_key)
        elif jwt_token:
            # Validate JWT
            tenant = await self._validate_jwt(jwt_token)
        
        if not tenant:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Invalid or missing authentication credentials"}
            )
        
        # Check rate limit
        if not self.tenant_manager.enforce_plan_limits(tenant.tenant_id, 'api_call'):
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Rate limit exceeded"}
            )
        
        # Inject tenant into request state
        request.state.tenant = tenant
        request.state.tenant_id = tenant.tenant_id
        
        # Log access
        logger.info(f"Tenant {tenant.tenant_id} ({tenant.name}) accessing {path}")
        
        # Process request
        response = await call_next(request)
        
        # Add tenant headers for debugging (optional)
        response.headers['X-Tenant-ID'] = tenant.tenant_id
        
        return response
    
    async def _validate_jwt(self, token: str) -> Optional[Any]:
        """Validate JWT token and return tenant"""
        try:
            import jwt
            from config import Config
            
            payload = jwt.decode(
                token,
                Config.JWT_SECRET_KEY,
                algorithms=[Config.JWT_ALGORITHM]
            )
            
            tenant_id = payload.get('sub')
            if tenant_id and self.tenant_manager:
                return self.tenant_manager.get_tenant_by_id(tenant_id)
            
            return None
        except Exception as e:
            logger.warning(f"JWT validation failed: {e}")
            return None

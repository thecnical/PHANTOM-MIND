"""
PHANTOM MIND v4.0 - Authentication API Routes
JWT-based auth for multi-tenant system
"""

from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timedelta
from loguru import logger

from models.tenant import UserLogin, UserRegister, TokenResponse


router = APIRouter(prefix="/api/auth", tags=["auth"])


# In-memory user storage (in production, use database)
users: dict = {}


def create_jwt_token(tenant_id: str, email: str, plan: str) -> str:
    """Create JWT access token"""
    try:
        import jwt
        from config import Config
        
        expires = datetime.utcnow() + timedelta(minutes=Config.JWT_EXPIRE_MINUTES)
        
        payload = {
            "sub": tenant_id,
            "email": email,
            "plan": plan,
            "exp": expires,
            "iat": datetime.utcnow()
        }
        
        token = jwt.encode(
            payload,
            Config.JWT_SECRET_KEY,
            algorithm=Config.JWT_ALGORITHM
        )
        
        return token
    except Exception as e:
        logger.error(f"Failed to create JWT: {e}")
        raise HTTPException(status_code=500, detail="Token creation failed")


@router.post("/register", response_model=TokenResponse)
async def register_user(user: UserRegister):
    """Register a new tenant account"""
    from engines.tenant_manager import TenantManager
    from config import Config
    
    if user.email in users:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create tenant
    tenant_manager = TenantManager(Config)
    tenant = tenant_manager.create_tenant(
        name=user.name,
        email=user.email,
        plan=user.plan
    )
    
    # Store user
    users[user.email] = {
        "tenant_id": tenant.tenant_id,
        "password": user.password,  # In production, hash this!
        "plan": user.plan
    }
    
    # Create token
    token = create_jwt_token(tenant.tenant_id, user.email, user.plan)
    
    logger.info(f"Registered new tenant: {tenant.tenant_id}")
    
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=Config.JWT_EXPIRE_MINUTES * 60,
        tenant_id=tenant.tenant_id
    )


@router.post("/login", response_model=TokenResponse)
async def login_user(credentials: UserLogin):
    """Login and get JWT token"""
    from config import Config
    
    if credentials.email not in users:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user = users[credentials.email]
    
    # In production, verify password hash!
    if user["password"] != credentials.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_jwt_token(user["tenant_id"], credentials.email, user["plan"])
    
    logger.info(f"User logged in: {credentials.email}")
    
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=Config.JWT_EXPIRE_MINUTES * 60,
        tenant_id=user["tenant_id"]
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(current_token: str):
    """Refresh JWT token"""
    try:
        import jwt
        from config import Config
        
        payload = jwt.decode(
            current_token,
            Config.JWT_SECRET_KEY,
            algorithms=[Config.JWT_ALGORITHM]
        )
        
        tenant_id = payload.get("sub")
        email = payload.get("email")
        plan = payload.get("plan")
        
        new_token = create_jwt_token(tenant_id, email, plan)
        
        return TokenResponse(
            access_token=new_token,
            token_type="bearer",
            expires_in=Config.JWT_EXPIRE_MINUTES * 60,
            tenant_id=tenant_id
        )
    except Exception as e:
        logger.error(f"Token refresh failed: {e}")
        raise HTTPException(status_code=401, detail="Invalid token")


@router.get("/me")
async def get_current_user(tenant_id: str):
    """Get current tenant info"""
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
        "created_at": tenant.created_at
    }

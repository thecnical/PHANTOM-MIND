"""
PHANTOM MIND v4.0 - Tenant Models
Pydantic models for multi-tenant system
"""

from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Dict, Any, List
from datetime import datetime


class Tenant(BaseModel):
    """Tenant account model"""
    tenant_id: str = Field(description="Unique tenant UUID4")
    name: str = Field(description="Tenant/organization name")
    email: str = Field(description="Admin email")
    plan: str = Field(description="starter|pro|enterprise")
    api_key: str = Field(description="API key for authentication")
    created_at: str = Field(description="Account creation timestamp")
    last_active: str = Field(description="Last activity timestamp")
    is_active: bool = Field(default=True, description="Whether tenant is active")
    feature_flags: Dict[str, bool] = Field(default_factory=dict, description="Feature flags")
    rate_limit_per_minute: int = Field(description="API rate limit")
    storage_limit_mb: int = Field(description="Storage limit in MB")
    max_attackers: int = Field(description="Maximum concurrent attackers")


class TenantStats(BaseModel):
    """Tenant usage statistics"""
    tenant_id: str = Field(description="Tenant ID")
    active_sessions: int = Field(description="Currently active sessions")
    total_attacks_detected: int = Field(description="Total attacks detected")
    storage_used_mb: float = Field(description="Storage used in MB")
    api_calls_this_month: int = Field(description="API calls this month")
    rate_limit_remaining: int = Field(description="Remaining rate limit")
    top_techniques: List[Dict[str, Any]] = Field(description="Top attack techniques")
    last_updated: str = Field(description="Stats last updated")


class UserLogin(BaseModel):
    """User login request"""
    email: str = Field(description="User email")
    password: str = Field(description="User password")


class UserRegister(BaseModel):
    """User registration request"""
    name: str = Field(description="Organization name")
    email: str = Field(description="Admin email")
    password: str = Field(description="Password")
    plan: str = Field(default="starter", description="Subscription plan")


class TokenResponse(BaseModel):
    """JWT token response"""
    access_token: str = Field(description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(description="Token expiry in seconds")
    tenant_id: str = Field(description="Tenant ID")


class JWTPayload(BaseModel):
    """JWT token payload"""
    sub: str = Field(description="Subject (tenant_id)")
    email: str = Field(description="User email")
    plan: str = Field(description="Subscription plan")
    exp: int = Field(description="Expiration timestamp")
    iat: int = Field(description="Issued at timestamp")

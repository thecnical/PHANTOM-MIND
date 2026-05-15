"""
PHANTOM MIND v2.0 - Dependency Injection
Common dependencies for API routes
"""

from fastapi import Depends
from typing import Optional
from config import Config

# Global orchestrator instance
_orchestrator_instance = None
_redis_instance = None
_db_instance = None


def get_orchestrator():
    """Get orchestrator instance from app state"""
    from fastapi import Request
    from fastapi import Depends as FastAPIDepends
    
    def _get(request: Request):
        return request.app.state.orchestrator
    
    return _get


def get_config() -> Config:
    """Get configuration instance"""
    return Config


def get_redis():
    """Get Redis client instance"""
    return _redis_instance


def get_db():
    """Get database instance"""
    return _db_instance

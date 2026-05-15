"""
PHANTOM MIND v2.0 - Custom Middleware
TimeGate middleware for temporal delay enforcement
"""

import logging
import time
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TimeGateMiddleware(BaseHTTPMiddleware):
    """
    TimeGate Middleware - Enforces temporal delay on API requests
    Simulates the temporal delay engine for API endpoints
    """
    
    def __init__(self, app, config: Config = Config()):
        super().__init__(app)
        self.config = config
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request through time gate"""
        start_time = time.time()
        
        # Skip delay for health check and websocket
        if request.url.path in ["/health", "/docs", "/ws/dashboard"]:
            return await call_next(request)
        
        # Apply temporal delay for API requests
        if request.url.path.startswith("/api/"):
            delay = 0.1  # Small delay for API (actual temporal delay is handled by engine)
            await asyncio.sleep(delay)
        
        response = await call_next(request)
        
        # Add timing header
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        
        return response


# Need asyncio import
import asyncio

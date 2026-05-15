"""
PHANTOM MIND v2.0 - API Layer
WebSocket endpoints and REST API routes
"""

from .websocket import websocket_router
from .routes_attackers import router as attackers_router
from .routes_predictions import router as predictions_router
from .routes_alerts import router as alerts_router

__all__ = ['websocket_router', 'attackers_router', 'predictions_router', 'alerts_router']

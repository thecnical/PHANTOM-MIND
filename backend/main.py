"""
PHANTOM MIND v4.0 - Main FastAPI Application
FastAPI application with WebSocket support, REST API routes,
and integration with all engine layers.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import logging
from datetime import datetime
from loguru import logger

from config import Config
from api.websocket import manager as websocket_manager

# API Routes
# from api.routes_sessions import router as sessions_router  # TODO: Create this file
from api.routes_ioc import router as ioc_router
from api.routes_replay import router as replay_router
from api.routes_mitre import router as mitre_router
from api.routes_siem import router as siem_router
from api.routes_auth import router as auth_router
from api.routes_admin import router as admin_router
from api.routes_reports import router as reports_router
from api.routes_intel import router as intel_router
from api.routes_autonomous import router as autonomous_router
from api.routes_assistant import router as assistant_router
from api.routes_compliance import router as compliance_router

config = Config()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting PHANTOM MIND v6.0 Enterprise Autonomous Intelligence Edition - Grok AI Powered")
    logger.info("PHANTOM MIND v6.0 started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down PHANTOM MIND v6.0")
    logger.info("PHANTOM MIND v6.0 shutdown complete")


app = FastAPI(
    title="PHANTOM MIND v5.0",
    description="Enterprise Autonomous Intelligence Edition - Advanced Deception and Red Team Automation Platform",
    version="5.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
# app.include_router(sessions_router)  # TODO: Create routes_sessions.py
app.include_router(ioc_router)
app.include_router(replay_router)
app.include_router(mitre_router)
app.include_router(siem_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(reports_router)
app.include_router(intel_router)
app.include_router(autonomous_router)
app.include_router(assistant_router)
app.include_router(compliance_router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "PHANTOM MIND v5.0",
        "version": "5.0.0",
        "edition": "Enterprise Autonomous Intelligence",
        "status": "operational",
        "endpoints": {
            "websocket": "/ws/dashboard",
            "rest_api": "/api",
            "docs": "/docs",
            "ioc": "/api/ioc",
            "honeytokens": "/api/honeytokens",
            "replay": "/api/replay",
            "mitre": "/api/mitre",
            "siem": "/api/siem",
            "auth": "/api/auth",
            "admin": "/api/admin",
            "reports": "/api/reports",
            "intel": "/api/intel",
            "autonomous": "/api/autonomous",
            "assistant": "/api/assistant",
            "compliance": "/api/compliance"
        },
        "features": [
            "Schrodinger Network Deception",
            "Honeytoken Management",
            "Attack Replay Engine",
            "MITRE ATT&CK Integration",
            "SIEM Integration",
            "Multi-Tenant System",
            "Professional Report Generation",
            "Threat Intelligence Platform",
            "Autonomous Defense Mode",
            "AI Red Team Assistant Panel",
            "Compliance Reporting Engine"
        ],
        "timestamp": datetime.now().isoformat()
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/system/status")
async def system_status():
    """Get overall system status"""
    orchestrator = get_orchestrator()
    layer_status = orchestrator.get_layer_status()
    
    return {
        "status": "operational",
        "timestamp": datetime.now().isoformat(),
        "layers": layer_status,
        "config": {
            "phantom_mode": Config.PHANTOM_MODE,
            "debug_mode": Config.DEBUG_MODE,
            "max_concurrent_attackers": Config.MAX_CONCURRENT_ATTACKERS
        }
    }


@app.get("/api/dashboard")
async def get_dashboard():
    """Get current dashboard state"""
    orchestrator = get_orchestrator()
    shared_state = orchestrator.get_shared_state()
    
    return {
        "timestamp": datetime.now().isoformat(),
        "state": shared_state
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=Config.DEBUG_MODE
    )

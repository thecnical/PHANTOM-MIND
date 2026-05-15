"""
PHANTOM MIND v4.0 - WebSocket Endpoints
Real-time dashboard updates via WebSocket
"""

import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Set
from datetime import datetime
from api.dependencies import get_orchestrator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

websocket_router = APIRouter()

class ConnectionManager:
    """Manage WebSocket connections"""
    
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        self.dashboard_connections: Set[WebSocket] = set()
    
    async def connect_dashboard(self, websocket: WebSocket):
        """Connect dashboard WebSocket"""
        await websocket.accept()
        self.dashboard_connections.add(websocket)
        logger.info(f"Dashboard connected. Total dashboard connections: {len(self.dashboard_connections)}")
    
    async def connect_attacker(self, attacker_id: str, websocket: WebSocket):
        """Connect attacker-specific WebSocket"""
        await websocket.accept()
        if attacker_id not in self.active_connections:
            self.active_connections[attacker_id] = set()
        self.active_connections[attacker_id].add(websocket)
        logger.info(f"Attacker {attacker_id} connected. Connections: {len(self.active_connections[attacker_id])}")
    
    def disconnect_dashboard(self, websocket: WebSocket):
        """Disconnect dashboard WebSocket"""
        self.dashboard_connections.discard(websocket)
        logger.info(f"Dashboard disconnected. Total dashboard connections: {len(self.dashboard_connections)}")
    
    def disconnect_attacker(self, attacker_id: str, websocket: WebSocket):
        """Disconnect attacker WebSocket"""
        if attacker_id in self.active_connections:
            self.active_connections[attacker_id].discard(websocket)
            if not self.active_connections[attacker_id]:
                del self.active_connections[attacker_id]
        logger.info(f"Attacker {attacker_id} disconnected")
    
    async def broadcast_to_dashboard(self, message: dict):
        """Broadcast message to all dashboard connections"""
        if not self.dashboard_connections:
            return
        
        disconnected = []
        for connection in self.dashboard_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending to dashboard: {e}")
                disconnected.append(connection)
        
        for conn in disconnected:
            self.disconnect_dashboard(conn)
    
    async def send_to_attacker(self, attacker_id: str, message: dict):
        """Send message to specific attacker connections"""
        if attacker_id not in self.active_connections:
            return
        
        disconnected = []
        for connection in self.active_connections[attacker_id]:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending to attacker {attacker_id}: {e}")
                disconnected.append(connection)
        
        for conn in disconnected:
            self.disconnect_attacker(attacker_id, conn)

manager = ConnectionManager()

@websocket_router.websocket("/ws/dashboard")
async def websocket_dashboard(websocket: WebSocket):
    """Dashboard WebSocket endpoint for real-time updates"""
    await manager.connect_dashboard(websocket)
    orchestrator = get_orchestrator()
    
    try:
        # Send initial state
        initial_state = orchestrator.get_shared_state()
        await websocket.send_json({
            "type": "dashboard_update",
            "data": initial_state,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep connection alive and handle incoming messages
        while True:
            data = await websocket.receive_json()
            logger.debug(f"Received from dashboard: {data}")
            
            # Handle ping/pong for keepalive
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    
    except WebSocketDisconnect:
        manager.disconnect_dashboard(websocket)
        logger.info("Dashboard WebSocket disconnected")
    except Exception as e:
        logger.error(f"Dashboard WebSocket error: {e}")
        manager.disconnect_dashboard(websocket)

@websocket_router.websocket("/ws/attacker/{attacker_id}")
async def websocket_attacker(attacker_id: str, websocket: WebSocket):
    """Attacker-specific WebSocket endpoint"""
    await manager.connect_attacker(attacker_id, websocket)
    orchestrator = get_orchestrator()
    
    try:
        # Send initial attacker state
        shared_state = orchestrator.get_shared_state()
        attacker_data = {
            "attacker_id": attacker_id,
            "profile": shared_state.get("profiles", {}).get(attacker_id),
            "predictions": shared_state.get("predictions", {}).get(attacker_id),
            "temporal_status": shared_state.get("temporal_status", {}).get(attacker_id)
        }
        await websocket.send_json({
            "type": "attacker_update",
            "data": attacker_data,
            "timestamp": datetime.now().isoformat()
        })
        
        while True:
            data = await websocket.receive_json()
            logger.debug(f"Received for attacker {attacker_id}: {data}")
            
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    
    except WebSocketDisconnect:
        manager.disconnect_attacker(attacker_id, websocket)
        logger.info(f"Attacker {attacker_id} WebSocket disconnected")
    except Exception as e:
        logger.error(f"Attacker WebSocket error: {e}")
        manager.disconnect_attacker(attacker_id, websocket)

async def broadcast_dashboard_update(message_type: str, data: dict):
    """Helper to broadcast dashboard update"""
    await manager.broadcast_to_dashboard({
        "type": message_type,
        "data": data,
        "timestamp": datetime.now().isoformat()
    })

async def broadcast_new_attacker(attacker_id: str, profile: dict):
    """Broadcast new attacker to dashboard"""
    await broadcast_dashboard_update("new_attacker", {
        "attacker_id": attacker_id,
        "profile": profile
    })

async def broadcast_profile_update(attacker_id: str, profile: dict):
    """Broadcast profile update to dashboard"""
    await broadcast_dashboard_update("profile_update", {
        "attacker_id": attacker_id,
        "profile": profile
    })

async def broadcast_prediction(attacker_id: str, prediction: dict):
    """Broadcast prediction to dashboard"""
    await broadcast_dashboard_update("prediction", {
        "attacker_id": attacker_id,
        "prediction": prediction
    })

async def broadcast_alert(alert: dict):
    """Broadcast alert to dashboard"""
    await broadcast_dashboard_update("alert", alert)

async def broadcast_ai_battle_update(battle_data: dict):
    """Broadcast AI battle update to dashboard"""
    await broadcast_dashboard_update("ai_battle_update", battle_data)

# v3.0: New broadcast functions for v3.0 features
async def broadcast_honeytoken_triggered(honeytoken_data: dict):
    """Broadcast honeytoken triggered event to dashboard"""
    await broadcast_dashboard_update("honeytoken_triggered", honeytoken_data)

async def broadcast_ioc_generated(ioc_data: dict):
    """Broadcast IOC generated event to dashboard"""
    await broadcast_dashboard_update("ioc_generated", ioc_data)

async def broadcast_replay_event(replay_data: dict):
    """Broadcast replay event to dashboard"""
    await broadcast_dashboard_update("replay_event", replay_data)

async def broadcast_decision_chain_update(decision_data: dict):
    """Broadcast decision chain update to dashboard"""
    await broadcast_dashboard_update("decision_chain_update", decision_data)

# v4.0: New broadcast functions for v4.0 features
async def broadcast_mitre_mapping(mapping_data: dict):
    """Broadcast MITRE technique mapping to dashboard"""
    await broadcast_dashboard_update("mitre_mapping", mapping_data)

async def broadcast_siem_event(siem_data: dict):
    """Broadcast SIEM forwarded event to dashboard"""
    await broadcast_dashboard_update("siem_event", siem_data)

async def broadcast_tenant_update(tenant_data: dict):
    """Broadcast tenant update to dashboard"""
    await broadcast_dashboard_update("tenant_update", tenant_data)

async def broadcast_report_generated(report_data: dict):
    """Broadcast report generation to dashboard"""
    await broadcast_dashboard_update("report_generated", report_data)

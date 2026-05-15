"""
PHANTOM MIND v5.0 - AI Assistant Panel API Routes
REST API endpoints for AI Red Team Assistant Panel
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from loguru import logger

from models.assistant import (
    ChatSession, AssistantType, AssistantRequest, AssistantResponse,
    AttackPlan, DefenseRecommendation, ComplianceGap, AssistantStats
)
from engines.ai_assistant import AIAssistantEngine
from config import Config

router = APIRouter(prefix="/api/assistant", tags=["ai-assistant"])

# Global engine instance (initialized in main.py)
assistant_engine: Optional[AIAssistantEngine] = None


def get_assistant_engine() -> AIAssistantEngine:
    """Dependency injection for AI assistant engine"""
    global assistant_engine
    if assistant_engine is None:
        raise HTTPException(status_code=503, detail="AI Assistant Engine not initialized")
    return assistant_engine


@router.post("/chat", response_model=AssistantResponse)
async def chat_with_assistant(
    request: AssistantRequest,
    tenant_id: str = Query(...),
    engine: AIAssistantEngine = Depends(get_assistant_engine)
):
    """Send message to AI assistant and get response"""
    try:
        response = await engine.chat(request, tenant_id)
        return response
    except Exception as e:
        logger.error(f"Error in chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions", response_model=List[ChatSession])
async def get_chat_sessions(
    tenant_id: str = Query(...),
    engine: AIAssistantEngine = Depends(get_assistant_engine)
):
    """Get all chat sessions for tenant"""
    try:
        sessions = engine.get_sessions(tenant_id)
        return sessions
    except Exception as e:
        logger.error(f"Error getting sessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{session_id}", response_model=ChatSession)
async def get_chat_session(
    session_id: str,
    engine: AIAssistantEngine = Depends(get_assistant_engine)
):
    """Get specific chat session"""
    try:
        session = engine.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        return session
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/attack-plan", response_model=AttackPlan)
async def generate_attack_plan(
    session_id: str = Query(...),
    target: str = Query(...),
    objectives: List[str] = Query(...),
    engine: AIAssistantEngine = Depends(get_assistant_engine)
):
    """Generate attack plan using AI"""
    try:
        plan = await engine.generate_attack_plan(session_id, target, objectives)
        return plan
    except Exception as e:
        logger.error(f"Error generating attack plan: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/defense-recommendation", response_model=DefenseRecommendation)
async def generate_defense_recommendation(
    session_id: str = Query(...),
    threat_description: str = Query(...),
    engine: AIAssistantEngine = Depends(get_assistant_engine)
):
    """Generate defense recommendation using AI"""
    try:
        recommendation = await engine.generate_defense_recommendation(session_id, threat_description)
        return recommendation
    except Exception as e:
        logger.error(f"Error generating defense recommendation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compliance-gaps", response_model=List[ComplianceGap])
async def identify_compliance_gaps(
    session_id: str = Query(...),
    framework: str = Query(...),
    current_state: str = Query(...),
    engine: AIAssistantEngine = Depends(get_assistant_engine)
):
    """Identify compliance gaps using AI"""
    try:
        gaps = await engine.identify_compliance_gaps(session_id, framework, current_state)
        return gaps
    except Exception as e:
        logger.error(f"Error identifying compliance gaps: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats", response_model=AssistantStats)
async def get_assistant_stats(engine: AIAssistantEngine = Depends(get_assistant_engine)):
    """Get AI assistant statistics"""
    try:
        stats = engine.get_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting assistant stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics")
async def get_assistant_metrics(engine: AIAssistantEngine = Depends(get_assistant_engine)):
    """Get AI assistant system metrics"""
    try:
        metrics = await engine.get_system_metrics()
        return metrics
    except Exception as e:
        logger.error(f"Error getting assistant metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/assistants")
async def get_available_assistants():
    """Get list of available AI assistants"""
    return {
        "assistants": [
            {
                "type": "attack_planner",
                "name": "Attack Planner",
                "description": "Generates attack strategies and MITRE-based plans"
            },
            {
                "type": "defense_analyst",
                "name": "Defense Analyst",
                "description": "Analyzes threats and recommends defenses"
            },
            {
                "type": "compliance_advisor",
                "name": "Compliance Advisor",
                "description": "Identifies compliance gaps and remediation"
            }
        ]
    }

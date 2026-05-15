"""
PHANTOM MIND v5.0 - Autonomous Defense API Routes
REST API endpoints for autonomous defense operations
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from loguru import logger

from models.autonomous import (
    DefenseRule, DefenseAction, DefenseWhitelist, DefenseStats,
    DefenseRequest, DefenseActionType, DefenseStatus
)
from engines.autonomous_defense import AutonomousDefenseEngine
from config import Config

router = APIRouter(prefix="/api/autonomous", tags=["autonomous-defense"])

# Global engine instance (initialized in main.py)
defense_engine: Optional[AutonomousDefenseEngine] = None


def get_defense_engine() -> AutonomousDefenseEngine:
    """Dependency injection for autonomous defense engine"""
    global defense_engine
    if defense_engine is None:
        raise HTTPException(status_code=503, detail="Autonomous Defense Engine not initialized")
    return defense_engine


@router.get("/rules", response_model=List[DefenseRule])
async def get_defense_rules(engine: AutonomousDefenseEngine = Depends(get_defense_engine)):
    """Get all defense rules"""
    try:
        rules = engine.get_rules()
        return rules
    except Exception as e:
        logger.error(f"Error getting defense rules: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/rules/{rule_id}", response_model=DefenseRule)
async def get_defense_rule(
    rule_id: str,
    engine: AutonomousDefenseEngine = Depends(get_defense_engine)
):
    """Get specific defense rule"""
    try:
        rule = engine.rules.get(rule_id)
        if not rule:
            raise HTTPException(status_code=404, detail="Rule not found")
        return rule
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting defense rule: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/rules/{rule_id}/toggle")
async def toggle_defense_rule(
    rule_id: str,
    engine: AutonomousDefenseEngine = Depends(get_defense_engine)
):
    """Toggle defense rule enabled status"""
    try:
        rule = engine.rules.get(rule_id)
        if not rule:
            raise HTTPException(status_code=404, detail="Rule not found")
        
        rule.enabled = not rule.enabled
        return {"rule_id": rule_id, "enabled": rule.enabled}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error toggling defense rule: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/evaluate")
async def evaluate_defense_action(
    rule_id: str,
    session_id: str,
    target: str,
    severity: str,
    event_data: dict = {},
    engine: AutonomousDefenseEngine = Depends(get_defense_engine)
):
    """Evaluate if defense action should be triggered"""
    try:
        action = await engine.evaluate_action(rule_id, session_id, target, severity, event_data)
        if action:
            return action
        return {"message": "No action triggered"}
    except Exception as e:
        logger.error(f"Error evaluating defense action: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/execute/{action_id}")
async def execute_defense_action(
    action_id: str,
    auto_approve: bool = False,
    engine: AutonomousDefenseEngine = Depends(get_defense_engine)
):
    """Execute defense action"""
    try:
        success = await engine.execute_action(action_id, auto_approve)
        if success:
            return {"action_id": action_id, "status": "executed"}
        return {"action_id": action_id, "status": "pending_approval"}
    except Exception as e:
        logger.error(f"Error executing defense action: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/rollback/{action_id}")
async def rollback_defense_action(
    action_id: str,
    engine: AutonomousDefenseEngine = Depends(get_defense_engine)
):
    """Rollback defense action"""
    try:
        success = await engine.rollback_action(action_id)
        if success:
            return {"action_id": action_id, "status": "rolled_back"}
        return {"action_id": action_id, "status": "rollback_failed"}
    except Exception as e:
        logger.error(f"Error rolling back defense action: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/actions", response_model=List[DefenseAction])
async def get_defense_actions(
    session_id: Optional[str] = Query(None),
    engine: AutonomousDefenseEngine = Depends(get_defense_engine)
):
    """Get defense actions, optionally filtered by session"""
    try:
        actions = engine.get_actions(session_id)
        return actions
    except Exception as e:
        logger.error(f"Error getting defense actions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/actions/{action_id}", response_model=DefenseAction)
async def get_defense_action(
    action_id: str,
    engine: AutonomousDefenseEngine = Depends(get_defense_engine)
):
    """Get specific defense action"""
    try:
        action = engine.actions.get(action_id)
        if not action:
            raise HTTPException(status_code=404, detail="Action not found")
        return action
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting defense action: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/whitelist", response_model=List[DefenseWhitelist])
async def get_whitelist(engine: AutonomousDefenseEngine = Depends(get_defense_engine)):
    """Get whitelist entries"""
    try:
        return list(engine.whitelist.values())
    except Exception as e:
        logger.error(f"Error getting whitelist: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/whitelist")
async def add_whitelist_entry(
    entry_type: str,
    value: str,
    reason: str,
    expires_at: Optional[str] = None,
    engine: AutonomousDefenseEngine = Depends(get_defense_engine)
):
    """Add whitelist entry"""
    try:
        entry = engine.add_whitelist_entry(entry_type, value, reason, expires_at)
        return entry
    except Exception as e:
        logger.error(f"Error adding whitelist entry: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/whitelist/{entry_id}")
async def remove_whitelist_entry(
    entry_id: str,
    engine: AutonomousDefenseEngine = Depends(get_defense_engine)
):
    """Remove whitelist entry"""
    try:
        success = engine.remove_whitelist_entry(entry_id)
        if success:
            return {"entry_id": entry_id, "status": "removed"}
        raise HTTPException(status_code=404, detail="Entry not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error removing whitelist entry: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats", response_model=DefenseStats)
async def get_defense_stats(engine: AutonomousDefenseEngine = Depends(get_defense_engine)):
    """Get defense statistics"""
    try:
        stats = engine.get_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting defense stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics")
async def get_defense_metrics(engine: AutonomousDefenseEngine = Depends(get_defense_engine)):
    """Get defense system metrics"""
    try:
        metrics = await engine.get_system_metrics()
        return metrics
    except Exception as e:
        logger.error(f"Error getting defense metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/check-whitelist")
async def check_whitelist(
    entry_type: str,
    value: str,
    engine: AutonomousDefenseEngine = Depends(get_defense_engine)
):
    """Check if value is whitelisted"""
    try:
        is_whitelisted = engine.is_whitelisted(entry_type, value)
        return {"entry_type": entry_type, "value": value, "whitelisted": is_whitelisted}
    except Exception as e:
        logger.error(f"Error checking whitelist: {e}")
        raise HTTPException(status_code=500, detail=str(e))

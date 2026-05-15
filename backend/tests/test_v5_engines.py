"""
PHANTOM MIND v6.0 - v5.0 Engine Tests
Unit tests for Threat Intelligence, Autonomous Defense, AI Assistant, Compliance Engine
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from config import Config
from engines.threat_intel import ThreatIntelligenceEngine
from engines.autonomous_defense import AutonomousDefenseEngine
from engines.ai_assistant import AIAssistantEngine
from engines.compliance_engine import ComplianceEngine


# ==================== Threat Intelligence Tests ====================

@pytest.mark.asyncio
async def test_threat_intel_start_stop(config):
    """Test Threat Intelligence engine lifecycle"""
    engine = ThreatIntelligenceEngine(config)
    await engine.start()
    assert engine.running is True
    assert engine.client is not None
    await engine.stop()
    assert engine.running is False


@pytest.mark.asyncio
async def test_threat_intel_fetch_recent_cves(config):
    """Test CVE fetching from NVD"""
    engine = ThreatIntelligenceEngine(config)
    await engine.start()
    
    # Mock the HTTP response
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "vulnerabilities": [
            {
                "cve": {
                    "id": "CVE-2024-0001",
                    "descriptions": [{"value": "Test vulnerability"}],
                    "published": "2024-01-01T00:00:00Z",
                    "references": [{"url": "https://example.com"}],
                    "metrics": {
                        "cvssMetricV31": [{
                            "cvssData": {"baseScore": 9.8, "baseSeverity": "CRITICAL"}
                        }]
                    }
                }
            }
        ]
    }
    mock_response.raise_for_status.return_value = None
    
    with patch.object(engine.client, 'get', return_value=mock_response):
        cves = await engine.fetch_recent_cves(limit=10)
        assert len(cves) == 1
        assert cves[0].cve_id == "CVE-2024-0001"
    
    await engine.stop()


@pytest.mark.asyncio
async def test_threat_intel_fetch_threat_actors_fallback(config):
    """Test threat actor fetching with fallback"""
    engine = ThreatIntelligenceEngine(config)
    await engine.start()
    
    # When MITRE API fails, should return fallback actors
    actors = await engine.fetch_threat_actors()
    assert len(actors) >= 3
    assert actors[0].actor_id is not None
    assert actors[0].name is not None
    
    await engine.stop()


@pytest.mark.asyncio
async def test_threat_intel_correlate(config):
    """Test threat intelligence correlation"""
    engine = ThreatIntelligenceEngine(config)
    await engine.start()
    
    correlation = await engine.correlate_with_session(
        session_id="test_session",
        detected_techniques=["T1566", "T1059"]
    )
    
    assert correlation.session_id == "test_session"
    assert correlation.risk_score >= 0.0
    assert isinstance(correlation.recommendations, list)
    
    await engine.stop()


# ==================== Autonomous Defense Tests ====================

@pytest.mark.asyncio
async def test_autonomous_defense_start_stop(config):
    """Test Autonomous Defense engine lifecycle"""
    engine = AutonomousDefenseEngine(config)
    await engine.start()
    assert engine.running is True
    assert len(engine.rules) >= 4
    await engine.stop()
    assert engine.running is False


@pytest.mark.asyncio
async def test_autonomous_defense_whitelist(config):
    """Test whitelist functionality"""
    engine = AutonomousDefenseEngine(config)
    await engine.start()
    
    # Test IP whitelist
    assert engine.is_whitelisted("ip", "127.0.0.1") is True
    assert engine.is_whitelisted("ip", "8.8.8.8") is False
    
    # Test adding custom whitelist
    entry = engine.add_whitelist_entry("ip", "192.168.1.100", "Test server")
    assert entry.value == "192.168.1.100"
    assert engine.is_whitelisted("ip", "192.168.1.100") is True
    
    await engine.stop()


@pytest.mark.asyncio
async def test_autonomous_defense_evaluate_action(config):
    """Test action evaluation and execution in safety mode"""
    engine = AutonomousDefenseEngine(config)
    await engine.start()
    
    # Should be in safety mode by default
    assert engine.safety_mode is True
    
    action = await engine.evaluate_action(
        rule_id="block-malicious-ip",
        session_id="test_session",
        target="10.0.0.1",
        severity="CRITICAL",
        event_data={"event_type": "malicious_connection"}
    )
    
    assert action is not None
    assert action.status.value == "pending"
    
    # Execute in safety mode - should log but not actually block
    success = await engine.execute_action(action.action_id, auto_approve=True)
    assert success is True
    assert action.status.value == "completed"
    assert "SAFETY MODE" in action.result
    
    await engine.stop()


@pytest.mark.asyncio
async def test_autonomous_defense_rollback(config):
    """Test action rollback in safety mode"""
    engine = AutonomousDefenseEngine(config)
    await engine.start()
    
    action = await engine.evaluate_action(
        rule_id="block-malicious-ip",
        session_id="test_session",
        target="10.0.0.1",
        severity="CRITICAL",
        event_data={}
    )
    
    await engine.execute_action(action.action_id, auto_approve=True)
    success = await engine.rollback_action(action.action_id)
    assert success is True
    assert action.status.value == "rolled_back"
    
    await engine.stop()


@pytest.mark.asyncio
async def test_autonomous_defense_stats(config):
    """Test defense statistics"""
    engine = AutonomousDefenseEngine(config)
    await engine.start()
    
    stats = engine.get_stats()
    assert stats.total_actions >= 0
    assert stats.blocked_ips >= 0
    assert stats.isolated_hosts >= 0
    
    await engine.stop()


# ==================== AI Assistant Tests ====================

@pytest.mark.asyncio
async def test_ai_assistant_start_stop(config):
    """Test AI Assistant engine lifecycle"""
    engine = AIAssistantEngine(config)
    await engine.start()
    assert engine.running is True
    assert engine.grok_client is not None
    await engine.stop()
    assert engine.running is False


@pytest.mark.asyncio
async def test_ai_assistant_chat(config):
    """Test AI chat functionality"""
    engine = AIAssistantEngine(config)
    await engine.start()
    
    from models.assistant import AssistantRequest, AssistantType
    
    request = AssistantRequest(
        assistant_type=AssistantType.DEFENSE_ANALYST,
        message="How do I protect against SQL injection?",
        context={}
    )
    
    # Mock Grok API response
    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "Use parameterized queries and input validation."}}]
    }
    
    with patch.object(engine.grok_client, 'post', return_value=mock_response):
        response = await engine.chat(request, tenant_id="test_tenant")
        assert response is not None
        assert response.session_id is not None
        assert len(response.response) > 0
    
    await engine.stop()


@pytest.mark.asyncio
async def test_ai_assistant_generate_attack_plan(config):
    """Test attack plan generation"""
    engine = AIAssistantEngine(config)
    await engine.start()
    
    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {
        "choices": [{"message": {"content": '{"phases": [{"phase": "Recon"}], "techniques": ["T1595"], "estimated_duration": "1 week", "risk_level": "MEDIUM"}'}}]
    }
    
    with patch.object(engine.grok_client, 'post', return_value=mock_response):
        plan = await engine.generate_attack_plan(
            session_id="test_session",
            target="example.com",
            objectives=["Find vulnerabilities"]
        )
        assert plan is not None
        assert plan.target == "example.com"
        assert len(plan.phases) > 0
    
    await engine.stop()


@pytest.mark.asyncio
async def test_ai_assistant_stats(config):
    """Test AI assistant statistics"""
    engine = AIAssistantEngine(config)
    await engine.start()
    
    stats = engine.get_stats()
    assert stats.total_sessions >= 0
    assert stats.total_messages >= 0
    
    await engine.stop()


# ==================== Compliance Engine Tests ====================

@pytest.mark.asyncio
async def test_compliance_engine_start_stop(config):
    """Test Compliance engine lifecycle"""
    engine = ComplianceEngine(config)
    await engine.start()
    assert engine.running is True
    assert len(engine.controls) >= 44  # 10+12+10+12
    await engine.stop()
    assert engine.running is False


@pytest.mark.asyncio
async def test_compliance_generate_report(config):
    """Test compliance report generation"""
    engine = ComplianceEngine(config)
    await engine.start()
    
    from models.compliance import ComplianceFramework
    
    report = await engine.generate_compliance_report(
        framework=ComplianceFramework.SOC2,
        tenant_id="test_tenant"
    )
    
    assert report is not None
    assert report.framework == ComplianceFramework.SOC2
    assert report.controls_assessed >= 10
    assert report.overall_score >= 0.0
    
    await engine.stop()


@pytest.mark.asyncio
async def test_compliance_update_control_status(config):
    """Test updating control status"""
    engine = ComplianceEngine(config)
    await engine.start()
    
    from models.compliance import ComplianceFramework, ControlStatus
    
    # Update a control to compliant
    success = engine.update_control_status(
        control_id="CC1.1",
        framework=ComplianceFramework.SOC2,
        status=ControlStatus.COMPLIANT,
        evidence=["Policy document approved"],
        notes="Reviewed and approved",
        tenant_id="test_tenant",
        performed_by="test_user"
    )
    
    assert success is True
    
    # Verify the control was updated
    control_key = f"{ComplianceFramework.SOC2.value}_CC1.1"
    assert engine.controls[control_key].status == ControlStatus.COMPLIANT
    
    await engine.stop()


@pytest.mark.asyncio
async def test_compliance_daily_briefing(config):
    """Test daily briefing generation"""
    engine = ComplianceEngine(config)
    await engine.start()
    
    briefing = await engine.generate_daily_briefing(tenant_id="test_tenant")
    
    assert briefing is not None
    assert briefing.tenant_id == "test_tenant"
    assert len(briefing.summary) > 0
    assert isinstance(briefing.compliance_status, dict)
    
    await engine.stop()


@pytest.mark.asyncio
async def test_compliance_stats(config):
    """Test compliance statistics"""
    engine = ComplianceEngine(config)
    await engine.start()
    
    stats = engine.get_stats()
    assert stats.active_controls >= 44
    assert stats.frameworks_monitored == 4
    assert stats.average_compliance_score >= 0.0
    
    await engine.stop()

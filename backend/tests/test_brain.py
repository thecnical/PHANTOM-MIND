"""
PHANTOM MIND v2.0 - Brain Tests
Unit tests for Phantom Brain
"""

import pytest
from engines.phantom_brain import PhantomBrain


@pytest.mark.asyncio
async def test_phantom_brain_generate_global_threat_model(config):
    """Test Phantom Brain global threat model generation"""
    brain = PhantomBrain(config)
    await brain.start()
    
    shared_state = {
        "attackers": {"attacker_1": {}, "attacker_2": {}},
        "profiles": {},
        "alerts": [{"level": "WARNING"}, {"level": "CRITICAL"}]
    }
    
    model = await brain.generate_global_threat_model(shared_state)
    assert model is not None
    assert "global_risk_level" in model
    assert "active_attackers" in model
    await brain.stop()


@pytest.mark.asyncio
async def test_phantom_brain_dossier_management(config):
    """Test Phantom Brain dossier management"""
    brain = PhantomBrain(config)
    await brain.start()
    
    shared_state = {
        "profiles": {"test_1": {"classification": "SCRIPT_KIDDIE"}},
        "predictions": {"test_1": {"predictions": []}},
        "temporal_status": {"test_1": {"remaining_seconds": 300}}
    }
    
    report = await brain.generate_threat_report("test_1", shared_state)
    assert report is not None
    
    dossier = brain.get_dossier("test_1")
    assert dossier is not None
    
    brain.reset_attacker("test_1")
    dossier_after_reset = brain.get_dossier("test_1")
    assert dossier_after_reset is None
    
    await brain.stop()

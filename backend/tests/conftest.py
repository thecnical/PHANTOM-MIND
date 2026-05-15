"""
PHANTOM MIND v2.0 - Pytest Configuration
"""

import pytest
from config import Config


@pytest.fixture
def config():
    """Provide configuration for tests"""
    return Config()


@pytest.fixture
def sample_attacker_data():
    """Provide sample attacker data for tests"""
    return {
        "attacker_id": "test_attacker_1",
        "type": "port_scan",
        "target": "test.com",
        "duration": 2.5,
        "success": True,
        "tool": "nmap",
        "payload_size": 500,
        "error_count": 0
    }

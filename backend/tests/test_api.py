"""
PHANTOM MIND v2.0 - API Tests
Tests for REST API endpoints
"""

import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    """Provide test client"""
    return TestClient(app)


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "PHANTOM MIND v2.0"


def test_health_endpoint(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_get_all_attackers(client):
    """Test get all attackers endpoint"""
    response = client.get("/api/attackers/")
    assert response.status_code == 200
    data = response.json()
    assert "count" in data
    assert "attackers" in data


def test_process_action(client):
    """Test process action endpoint"""
    action_data = {
        "attacker_id": "test_attacker",
        "type": "port_scan",
        "target": "test.com",
        "duration": 2.5,
        "success": True,
        "tool": "nmap"
    }
    response = client.post("/api/attackers/action", json=action_data)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "processed"


def test_get_all_predictions(client):
    """Test get all predictions endpoint"""
    response = client.get("/api/predictions/")
    assert response.status_code == 200
    data = response.json()
    assert "count" in data


def test_get_alerts(client):
    """Test get alerts endpoint"""
    response = client.get("/api/alerts/")
    assert response.status_code == 200
    data = response.json()
    assert "count" in data
    assert "alerts" in data

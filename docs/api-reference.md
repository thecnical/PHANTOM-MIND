# PHANTOM MIND v2.0 - API Reference

## Base URL
- **Development**: `http://localhost:8000`
- **WebSocket**: `ws://localhost:8000/ws/dashboard`

## WebSocket Endpoints

### Dashboard WebSocket
```
ws://localhost:8000/ws/dashboard
```

**Description**: Real-time dashboard updates for all attackers

**Message Types**:
- `new_attacker` - New attacker detected
- `profile_update` - Attacker profile updated
- `prediction` - New prediction generated
- `alert` - New alert triggered
- `ai_battle_update` - AI battle status update
- `dashboard_update` - Full dashboard state update
- `connected` - Connection status change
- `error` - Error notification

**Example Response**:
```json
{
  "type": "new_attacker",
  "data": {
    "attacker_id": "attacker_001",
    "profile": {
      "classification": "SCRIPT_KIDDIE",
      "confidence": 0.85
    }
  },
  "timestamp": "2026-01-01T00:00:00"
}
```

### Attacker-Specific WebSocket
```
ws://localhost:8000/ws/attacker/{attacker_id}
```

**Description**: Real-time updates for a specific attacker

## REST API Endpoints

### System Endpoints

#### Health Check
```
GET /health
```

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2026-01-01T00:00:00"
}
```

#### Root
```
GET /
```

**Response**:
```json
{
  "name": "PHANTOM MIND v2.0",
  "version": "2.0.0",
  "description": "Next-generation cognitive deception and defense platform",
  "endpoints": {
    "websocket": "/ws/dashboard",
    "rest_api": "/api",
    "docs": "/docs"
  },
  "status": "operational"
}
```

#### System Status
```
GET /api/system/status
```

**Response**:
```json
{
  "status": "operational",
  "timestamp": "2026-01-01T00:00:00",
  "layers": {
    "schrodinger": true,
    "psychographic": true,
    "temporal": true,
    "predictive": true,
    "ai_vs_ai": true,
    "brain": true
  },
  "config": {
    "phantom_mode": "active",
    "debug_mode": false,
    "max_concurrent_attackers": 100
  }
}
```

#### Dashboard State
```
GET /api/dashboard
```

**Response**:
```json
{
  "timestamp": "2026-01-01T00:00:00",
  "state": {
    "attackers": {},
    "profiles": {},
    "predictions": {},
    "alerts": []
  }
}
```

### Attacker Endpoints

#### Get All Attackers
```
GET /api/attackers/
```

**Response**:
```json
{
  "count": 2,
  "attackers": {
    "attacker_001": {
      "attacker_id": "attacker_001",
      "first_seen": "2026-01-01T00:00:00",
      "action_count": 45,
      "last_action": "2026-01-01T00:15:00",
      "ip": "192.168.1.100",
      "score": 3.2
    }
  },
  "timestamp": "2026-01-01T00:15:00"
}
```

#### Get Attacker Details
```
GET /api/attackers/{attacker_id}
```

**Response**:
```json
{
  "attacker_id": "attacker_001",
  "attacker": {
    "attacker_id": "attacker_001",
    "first_seen": "2026-01-01T00:00:00",
    "action_count": 45
  },
  "profile": {
    "classification": "SCRIPT_KIDDIE",
    "confidence": 0.85,
    "speed_score": 92.0
  },
  "predictions": {
    "predictions": [
      {"action": "port_scan", "confidence": 0.88}
    ]
  },
  "temporal_status": {
    "remaining_seconds": 120,
    "progress": 0.75
  }
}
```

#### Process Attacker Action
```
POST /api/attackers/action
```

**Request Body**:
```json
{
  "attacker_id": "attacker_001",
  "type": "port_scan",
  "target": "target.com",
  "duration": 2.5,
  "success": true,
  "tool": "nmap",
  "payload_size": 500,
  "error_count": 0
}
```

**Response**:
```json
{
  "status": "processed",
  "attacker_id": "attacker_001",
  "action_type": "port_scan",
  "timestamp": "2026-01-01T00:15:00"
}
```

#### Reset Attacker
```
POST /api/attackers/{attacker_id}/reset
```

**Response**:
```json
{
  "status": "reset",
  "attacker_id": "attacker_001",
  "timestamp": "2026-01-01T00:15:00"
}
```

### Prediction Endpoints

#### Get All Predictions
```
GET /api/predictions/
```

**Response**:
```json
{
  "count": 2,
  "predictions": {
    "attacker_001": {
      "attacker_id": "attacker_001",
      "predictions": [
        {"action": "port_scan", "confidence": 0.88}
      ]
    }
  }
}
```

#### Get Attacker Predictions
```
GET /api/predictions/{attacker_id}
```

**Response**:
```json
{
  "attacker_id": "attacker_001",
  "predictions": {
    "attacker_id": "attacker_001",
    "predictions": [
      {"action": "port_scan", "confidence": 0.88}
    ]
  }
}
```

### Alert Endpoints

#### Get Alerts
```
GET /api/alerts/
```

**Response**:
```json
{
  "count": 3,
  "alerts": [
    {
      "id": "alert_001",
      "level": "CRITICAL",
      "message": "Attacker temporal delay complete",
      "attacker_id": "attacker_001",
      "timestamp": "2026-01-01T00:08:00",
      "type": "temporal_release_complete",
      "acknowledged": false
    }
  ]
}
```

#### Acknowledge Alert
```
POST /api/alerts/{alert_id}/acknowledge
```

**Request Body**:
```json
{
  "alert_id": "alert_001"
}
```

**Response**:
```json
{
  "status": "acknowledged",
  "alert_id": "alert_001",
  "timestamp": "2026-01-01T00:15:00"
}
```

## Error Responses

All endpoints may return error responses:

```json
{
  "detail": "Error message description"
}
```

**HTTP Status Codes**:
- `200` - Success
- `404` - Resource not found
- `500` - Internal server error

## Rate Limiting

- API Rate Limit: 100 requests per minute (configurable)
- WebSocket Rate Limit: 50 messages per minute (configurable)

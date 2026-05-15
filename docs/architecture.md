# PHANTOM MIND v2.0 - Architecture Documentation

## System Overview

PHANTOM MIND v2.0 is a multi-layered cybersecurity platform that combines cognitive deception, temporal delays, predictive analytics, and AI-powered defense mechanisms to detect, deceive, and defend against cyber threats.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     Frontend (React)                            │
│              Port 3000 - Dashboard & Visualization               │
├─────────────────────────────────────────────────────────────────┤
│  WebSocket (ws://localhost:8000/ws/dashboard)                    │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│              Backend (FastAPI) - Port 8000                      │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Layer 1    │  │   Layer 2    │  │   Layer 3    │          │
│  │ Schrodinger  │  │ Psychographic│  │   Temporal   │          │
│  │   Network    │  │   Profiler   │  │    Engine    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Layer 4    │  │   Layer 5    │  │   Claude AI  │          │
│  │  Predictive  │  │   AI vs AI   │  │     Brain     │          │
│  │   Strike     │  │   Poisoning  │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└────────────────────────────┬────────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        ▼                    ▼                    ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│     Redis     │    │   PostgreSQL   │    │   Network     │
│  (Snapshots)  │    │  (Profiles)   │    │  (Traffic)    │
└───────────────┘    └───────────────┘    └───────────────┘
```

## Layer Architecture

### Layer 1: Schrödinger Network Engine
- **Purpose**: Creates simultaneous real and fake network environments
- **Key Features**:
  - Dynamic port/service mimicry
  - Real/phantom response swapping based on attacker behavior
  - Network traffic analysis with Scapy
  - Attacker scoring based on interaction patterns
- **Data Flow**: Network traffic → Analysis → Real/Phantom Response Decision → Orchestrator

### Layer 2: Psychographic Profiler Engine
- **Purpose**: AI-powered attacker psychology analysis
- **Key Features**:
  - Attacker classification (Script Kiddie, APT Agent, Insider Threat, AI Bot)
  - Speed, knowledge level, and timing pattern analysis
  - Tool signature detection
  - Counter-strategy recommendation
  - Claude AI integration for enhanced profiling
- **Data Flow**: Attacker actions → Pattern Analysis → Classification → Orchestrator

### Layer 3: Temporal Delay Engine
- **Purpose**: Intercepts and delays attacker interactions
- **Key Features**:
  - 480-second (8-minute) temporal delay
  - Frozen snapshot serving during delay
  - Background analysis while delayed
  - Alert generation before attack completion
  - Freeze/unfreeze controls per attacker
- **Data Flow**: Attacker request → Snapshot Creation → Delay Period → Background Analysis → Real Processing

### Layer 4: Predictive Strike Engine
- **Purpose**: 3-moves-ahead attack prediction
- **Key Features**:
  - Attack chain prediction with confidence scores
  - Honeytoken generation (fake credentials/data)
  - Breadcrumb planting for infrastructure exposure
  - Attacker infrastructure extraction (IPs, domains, tools)
  - False intelligence injection
- **Data Flow**: Profile Data → Prediction Model → Honeytokens/Breadcrumbs → Orchestrator

### Layer 5: AI vs AI Poisoning Engine
- **Purpose**: Detects and counters AI-powered attacks
- **Key Features**:
  - AI detection based on timing and behavior patterns
  - Adversarial payload generation
  - Data poisoning to confuse attacker AI
  - AI battle simulation (defender vs attacker AI)
  - Detection and poisoning statistics
- **Data Flow**: Attacker Data → AI Detection → Adversarial Response → Battle Simulation

### Phantom Brain (Claude AI)
- **Purpose**: Central AI decision engine
- **Key Features**:
  - Multi-layer data processing and integration
  - Threat assessment and decision making
  - Attacker dossier management
  - Human-readable threat report generation
  - Global threat model updates
- **Data Flow**: All Layer Data → Analysis → Decision → Report Generation

## Data Flow

```
Attacker Action
    ↓
Layer 1 (Schrodinger) - Network Analysis
    ↓
Layer 2 (Psychographic) - Profiling
    ↓
Phantom Brain - Profile Enhancement
    ↓
Layer 3 (Temporal) - Delay & Snapshot
    ↓
Layer 4 (Predictive) - Prediction & Honeytokens
    ↓
Layer 5 (AI vs AI) - AI Detection & Battle
    ↓
Phantom Brain - Final Decision & Report
    ↓
WebSocket Update to Dashboard
```

## Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.11)
- **Async Runtime**: asyncio
- **AI Integration**: Anthropic Claude API (claude-opus-4-20250514)
- **Network**: Scapy
- **Cache**: Redis 7
- **Database**: PostgreSQL 15 with SQLAlchemy async
- **Data Validation**: Pydantic v2
- **Logging**: Loguru

### Frontend
- **Framework**: React 18
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Icons**: Lucide React
- **Charts**: Recharts
- **HTTP Client**: Axios
- **WebSocket**: Native WebSocket API

### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Reverse Proxy**: Nginx
- **Process Management**: Uvicorn

## Security Considerations

1. **Authorization**: System designed for authorized penetration testing only
2. **Network Isolation**: Recommended to run in isolated network environment
3. **Data Retention**: Configurable data retention policies
4. **Access Control**: Implement proper authentication for production
5. **Rate Limiting**: API and WebSocket rate limits configurable
6. **Encryption**: Optional encryption key for sensitive data

## Performance Metrics

- **Temporal Delay**: 480 seconds (configurable)
- **Max Concurrent Attackers**: 100 (configurable)
- **Processing Intervals**:
  - Network: 0.1s
  - Profiling: 1.0s
  - Temporal: 0.5s
  - Prediction: 2.0s
  - AI Battle: 5.0s
  - Brain Analysis: 10.0s

## Scalability

- Horizontal scaling via Docker Compose
- Redis for distributed caching
- PostgreSQL connection pooling (default: 20)
- Async processing for high throughput

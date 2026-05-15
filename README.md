# PHANTOM MIND v2.0 - PHANTOM MIND CONTROL CENTER

## Next-Generation Cognitive Deception and Defense Platform

**Authorized Red Team + Blue Team Operations Only**

PHANTOM MIND is a sophisticated cybersecurity platform that combines multiple advanced defense layers to detect, deceive, and defend against cyber threats in real-time.

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     PHANTOM MIND CONTROL CENTER                    │
│                    (React Dashboard - Port 3000)                  │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐           │
│  │   Map    │ │ Profile  │ │ Temporal │ │Prediction│           │
│  │          │ │  Card    │ │  Delay   │ │  Radar   │           │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘           │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐           │
│  │AI Battle │ │  Alert   │ │  Threat  │ │  System  │           │
│  │  Arena   │ │   Feed   │ │  Intel   │ │  Status  │           │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘           │
└─────────────────────────────────────────────────────────────────┘
                              │ WebSocket
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                 PHANTOM BRAIN (FastAPI - Port 8000)              │
│                    Orchestrator + 5 Engine Layers                │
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
└─────────────────────────────────────────────────────────────────┘
         │              │              │              │
         ▼              ▼              ▼              ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│     Redis       │ │    PostgreSQL   │ │   Network       │
│  (Snapshots)    │ │  (Profiles)     │ │  (Traffic)      │
└─────────────────┘ ┌─────────────────┘ ┌─────────────────┘
```

### Layer 1 - Schrödinger Network Engine
- Creates simultaneous real and fake network environments
- Dynamically swaps between real/phantom responses based on attacker behavior
- Implements dynamic port/service mimicry
- Built with Python + Scapy

### Layer 2 - Psychographic Profiler Engine
- AI-powered attacker psychology analyzer
- Classifies attackers: Script Kiddie / APT Agent / Insider Threat / AI Bot
- Tracks speed, knowledge level, tool signatures, timing patterns
- Outputs confidence scores and counter-strategies

### Layer 3 - Temporal Delay Engine
- Intercepts all attacker interactions
- Delays real processing by 8 minutes (480 seconds)
- Serves frozen snapshots while analyzing in background
- Alerts defenders BEFORE attacks land

### Layer 4 - Predictive Counter Strike Engine
- 3-moves-ahead attack prediction
- Auto-generates honeytokens (fake credentials/data)
- Plants breadcrumbs to expose attacker infrastructure
- Extracts attacker IPs, domains, and tool signatures

### Layer 5 - AI vs AI Poisoning Engine
- Detects AI-powered attacks
- Generates adversarial payloads
- Poisons reconnaissance data
- Injects false intelligence to confuse attacker AI

### Phantom Brain (Claude AI)
- Central AI decision engine
- Processes data from all 5 layers
- Makes final decisions on real vs phantom
- Maintains attacker dossiers
- Generates human-readable threat reports

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (recommended)
- (Optional) Claude API Key for enhanced AI features

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd phantom-mind-v2
```

2. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your configuration
# Set CLAUDE_API_KEY for enhanced AI features
```

3. **Install Python dependencies**
```bash
cd backend
pip install -r requirements.txt
```

4. **Install Node dependencies**
```bash
cd frontend
npm install
```

### Running the System

**Option 1: Docker Compose (Recommended)**

```bash
# Start all services (phantom-brain, redis, postgres, frontend, nginx)
docker-compose up -d

# View logs
docker-compose logs -f phantom-brain
```

**Option 2: Manual Start**

```bash
# Terminal 1 - Start Backend (Phantom Brain)
cd backend
python orchestrator.py

# Terminal 2 - Start Frontend
cd frontend
npm run dev
```

### Access Points

- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **WebSocket Dashboard**: ws://localhost:8000/ws/dashboard

---

## 📡 API Documentation

### WebSocket Endpoints

#### Dashboard WebSocket
```
ws://localhost:8000/ws/dashboard
```
Real-time dashboard updates with message types:
- `new_attacker` - New attacker detected
- `profile_update` - Attacker profile updated
- `prediction` - New prediction generated
- `alert` - New alert triggered
- `ai_battle_update` - AI battle status update
- `dashboard_update` - Full dashboard state update

#### Attacker-Specific WebSocket
```
ws://localhost:8000/ws/attacker/{attacker_id}
```
Real-time updates for specific attacker.

### REST Endpoints

#### Attackers
- `GET /api/attackers` - Get all attackers
- `GET /api/attackers/{attacker_id}` - Get attacker details
- `POST /api/attackers/action` - Process attacker action
- `POST /api/attacker/{attacker_id}/reset` - Reset attacker data

#### Predictions
- `GET /api/predictions` - Get all predictions
- `GET /api/predictions/{attacker_id}` - Get attacker predictions

#### Alerts
- `GET /api/alerts` - Get recent alerts
- `POST /api/alerts/{alert_id}/acknowledge` - Acknowledge alert

#### Temporal
- `GET /api/temporal/status` - Get temporal delay status
- `POST /api/temporal/{attacker_id}/freeze` - Freeze attacker snapshot
- `POST /api/temporal/{attacker_id}/unfreeze` - Unfreeze attacker snapshot

#### Honeytokens & Breadcrumbs
- `GET /api/honeytokens` - Get honeytokens
- `POST /api/honeytokens/generate` - Generate honeytoken
- `GET /api/breadcrumbs` - Get breadcrumbs
- `POST /api/breadcrumbs/plant` - Plant breadcrumb

#### AI Battles
- `GET /api/ai-battles` - Get AI battles
- `POST /api/ai-battles/initiate` - Initiate AI battle

#### Reports & Intelligence
- `GET /api/reports/{attacker_id}` - Generate threat report
- `GET /api/global-threat-model` - Get global threat model

#### System
- `GET /api/dashboard` - Get dashboard state
- `GET /api/system/status` - Get system status
- `GET /health` - Health check endpoint

---

## 🎯 Dashboard Guide

### Live Attacker Map
- Real-time visualization of attack origins on world map
- Color-coded by risk level (Red=Critical, Orange=Warning, Blue=Monitoring)
- Click on attacker dots for detailed tooltips
- Animated connection lines to defended server
- Legend showing threat levels

### Profile Card
- Auto-generated avatar based on attacker type
- Type badge: SCRIPT_KIDDIE / APT_AGENT / INSIDER_THREAT / AI_POWERED_BOT
- Threat level bar (0-100) with color coding
- Current phase in kill chain
- Temporal delay countdown timer
- Predicted next action with confidence score
- Classification confidence indicator

### Temporal Delay Panel
- Circular countdown timers for each attacker
- Freeze/Unfreeze controls per attacker
- Snapshot age indicators
- Snapshot IDs
- Progress bars showing delay completion
- Status legend (Running/Frozen)

### Prediction Radar
- Radar chart showing attack type probabilities
- Real-time updates from WebSocket
- Top 3 predictions with confidence scores
- AI reasoning display
- Status indicators (Real-time, High Confidence)

### AI Battle Arena
- Attacker AI vs Defender AI statistics
- Win/loss rates for both sides
- Adversarial payload count
- Win/Loss ratio visualization
- Detection rate indicator
- Sound toggle for battle alerts

### Alert Feed
- Severity counts (Imminent, Critical, Warning, Info)
- Expandable alert cards with details
- Current phase, predicted action, time to impact
- Recommended actions
- Confidence score bars
- Acknowledge button for each alert
- Auto-scroll toggle
- Export to text file
- Sound toggle for alerts

### Threat Intel Report
- Tabbed interface (Dossier, Exposure, Recommendations)
- Attacker dossier with origin, tactics, infrastructure
- Risk score visualization
- Exposed ports and vulnerable services
- Data at risk assessment
- Prioritized recommendations

### Keyboard Shortcuts
- `A` - Acknowledge selected alert
- `F` - Freeze selected attacker

---

## 🧪 Testing

### Running Simulation

```bash
cd backend
python simulation.py
```

This simulates 4 attacker types simultaneously for 5 minutes:
- SCRIPT_KIDDIE - Fast noisy random scans
- APT_AGENT - Slow methodical recon
- INSIDER_THREAT - Targeted specific access
- AI_BOT - Perfect timing patterns

The simulation shows how each layer responds and generates reports.

---

## 🔧 Configuration

### Key Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `CLAUDE_API_KEY` | Claude API key for enhanced AI | None |
| `REDIS_URL` | Redis connection string | redis://localhost:6379/0 |
| `POSTGRES_URL` | PostgreSQL connection string | postgresql://... |
| `TEMPORAL_DELAY_SECONDS` | Temporal delay duration | 480 |
| `MAX_CONCURRENT_ATTACKERS` | Max concurrent attackers | 100 |
| `ENABLE_SCHRODINGER` | Enable Layer 1 | true |
| `ENABLE_PSYCHOGRAPHIC` | Enable Layer 2 | true |
| `ENABLE_TEMPORAL` | Enable Layer 3 | true |
| `ENABLE_PREDICTIVE` | Enable Layer 4 | true |
| `ENABLE_AI_VS_AI` | Enable Layer 5 | true |
| `ENABLE_BRAIN` | Enable Claude AI Brain | true |

See `.env.example` for all available configuration options.

---

## 📁 Project Structure

```
phantom-mind-v2/
├── backend/
│   ├── main.py                    # FastAPI application
│   ├── orchestrator.py            # Main orchestrator
│   ├── config.py                  # Central configuration
│   ├── simulation.py              # Test simulation
│   ├── requirements.txt           # Python dependencies
│   ├── engines/
│   │   ├── __init__.py
│   │   ├── schrodinger_network.py    # Layer 1
│   │   ├── psychographic_profiler.py # Layer 2
│   │   ├── temporal_engine.py         # Layer 3
│   │   ├── predictive_strike.py       # Layer 4
│   │   ├── ai_vs_ai.py                # Layer 5
│   │   └── phantom_brain.py           # Claude AI Brain
│   ├── api/
│   │   ├── __init__.py
│   │   ├── websocket.py               # WebSocket endpoints
│   │   ├── routes_attackers.py        # Attacker routes
│   │   ├── routes_predictions.py      # Prediction routes
│   │   ├── routes_alerts.py           # Alert routes
│   │   ├── middleware.py              # Custom middleware
│   │   └── dependencies.py             # Dependency injection
│   ├── models/
│   │   ├── __init__.py
│   │   ├── attacker.py                # Attacker models
│   │   ├── alert.py                   # Alert models
│   │   ├── snapshot.py                # Snapshot models
│   │   └── prediction.py              # Prediction models
│   ├── db/
│   │   ├── __init__.py
│   │   ├── database.py                # Database connection
│   │   ├── redis_client.py            # Redis client
│   │   └── migrations/                # Alembic migrations
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py                # Pytest configuration
│       ├── test_engines.py            # Engine tests
│       ├── test_api.py                # API tests
│       └── test_brain.py              # Brain tests
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── MainDashboard.jsx       # Main dashboard
│   │   │   ├── AttackerMap.jsx         # World map
│   │   │   ├── ProfileCard.jsx         # Profile display
│   │   │   ├── TemporalStatus.jsx      # Delay status
│   │   │   ├── PredictionMeter.jsx     # Radar chart
│   │   │   ├── AIBattleStatus.jsx      # AI battle stats
│   │   │   ├── AlertFeed.jsx           # Alert log
│   │   │   └── ThreatIntelReport.jsx   # Intel report
│   │   ├── hooks/
│   │   │   ├── useWebSocket.js         # WebSocket hook
│   │   │   ├── useAttackers.js         # Attacker data hook
│   │   │   ├── useAlerts.js            # Alert hook
│   │   │   └── usePredictions.js       # Prediction hook
│   │   ├── services/
│   │   │   ├── websocket.service.js    # WebSocket service
│   │   │   ├── api.service.js          # API service
│   │   │   └── mockdata.service.js     # Mock data service
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── tailwind.config.js
│   └── vite.config.js
├── infra/
│   ├── nginx.conf                      # Nginx reverse proxy
│   ├── Dockerfile.backend             # Backend Dockerfile
│   ├── Dockerfile.frontend            # Frontend Dockerfile
│   └── redis.conf                     # Redis configuration
├── docs/
│   ├── architecture.md                # Architecture documentation
│   ├── api-reference.md               # API reference
│   ├── ethical-use.md                 # Ethical use guidelines
│   └── setup-guide.md                 # Setup guide
├── docker-compose.yml                 # Service orchestration
├── .env.example                       # Environment template
├── requirements.txt                   # Python dependencies
├── package.json                       # Node dependencies
└── README.md                          # This file
```

---

## 🛡️ Security Considerations

- **Authorization Required**: This system is for authorized penetration testing and defensive security research only
- **Claude API**: Optional but recommended for enhanced AI decision-making
- **Network Isolation**: Run in isolated network environment during testing
- **Data Retention**: Configure appropriate data retention policies
- **Access Control**: Implement proper authentication for production use
- **Rate Limiting**: API and WebSocket rate limits are configurable

---

## ⚠️ Ethical Disclaimer

**IMPORTANT LEGAL DISCLAIMER**

PHANTOM MIND is a sophisticated cybersecurity platform designed for authorized security professionals. 

**Authorized Use Only:**
- This software is intended for authorized penetration testing, red team operations, and defensive security research
- Use only on networks and systems you own or have explicit written permission to test
- Unauthorized use on networks you do not own or have permission to test may be illegal

**User Responsibility:**
- Users are solely responsible for ensuring compliance with all applicable laws and regulations
- The authors assume no liability for misuse, unauthorized use, or any damages resulting from use of this software
- This tool should never be used for malicious purposes or to harm others

**Data Collection:**
- The system may collect network traffic data for analysis purposes
- Ensure proper consent and compliance with privacy laws when collecting data
- Implement appropriate data retention and deletion policies

**Legal Compliance:**
- Consult with legal counsel before deployment in production environments
- Ensure compliance with local, state, and federal laws
- Obtain proper authorization before any security testing activities

**No Warranty:**
- This software is provided "as is" without warranty of any kind
- The authors disclaim all warranties, express or implied
- Use at your own risk

By using PHANTOM MIND, you agree to these terms and accept full responsibility for your actions.

---

## 📞 Support

For issues, questions, or authorized deployment assistance, please refer to your organization's security operations center or contact the development team through authorized channels.

---

## 📄 License

**IMPORTANT**: This software is for authorized penetration testing and defensive security research only. Unauthorized use is prohibited.

---

**Version**: 2.0.0  
**Last Updated**: 2026

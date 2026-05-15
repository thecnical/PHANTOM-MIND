# PHANTOM MIND v2.0 - Setup Guide

## Prerequisites

### Required Software
- **Python**: 3.11 or higher
- **Node.js**: 18 or higher
- **Docker**: 20.10 or higher
- **Docker Compose**: 2.0 or higher
- **Git**: For cloning the repository

### Optional Software
- **Claude API Key**: For enhanced AI features (get at https://console.anthropic.com/)

## Installation Steps

### 1. Clone the Repository

```bash
git clone <repository-url>
cd phantom-mind-v2
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and set your configuration:
- Set `CLAUDE_API_KEY` for AI features (optional but recommended)
- Adjust other settings as needed (ports, delays, thresholds)

### 3. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 4. Install Node Dependencies

```bash
cd frontend
npm install
```

### 5. Initialize Database (Optional)

If using PostgreSQL:
```bash
cd backend
alembic upgrade head
```

## Running the System

### Option 1: Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f phantom-brain

# Stop all services
docker-compose down
```

### Option 2: Manual Start

#### Terminal 1 - Backend

```bash
cd backend
python orchestrator.py
```

#### Terminal 2 - Frontend

```bash
cd frontend
npm run dev
```

#### Terminal 3 - Redis (if not using Docker)

```bash
redis-server
```

#### Terminal 4 - PostgreSQL (if not using Docker)

```bash
# Start PostgreSQL service per your OS
```

## Verification

### Check Backend Health

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2026-01-01T00:00:00"
}
```

### Check Frontend

Open browser and navigate to: `http://localhost:3000`

### Check API Documentation

Open browser and navigate to: `http://localhost:8000/docs`

## Running Simulation

To test the system with simulated attackers:

```bash
cd backend
python simulation.py
```

This simulates 4 attacker types for 5 minutes:
- SCRIPT_KIDDIE
- APT_AGENT
- INSIDER_THREAT
- AI_BOT

## Troubleshooting

### Backend Won't Start

**Issue**: Port 8000 already in use
```bash
# Find process using port 8000
netstat -ano | findstr :8000  # Windows
lsof -i :8000  # Linux/Mac

# Kill the process or change port in .env
```

**Issue**: Claude API key missing
```bash
# Set CLAUDE_API_KEY in .env or skip AI features by setting ENABLE_BRAIN=false
```

### Frontend Won't Start

**Issue**: Port 3000 already in use
```bash
# Kill process or change port in vite.config.js
```

**Issue**: Dependencies not installed
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Docker Issues

**Issue**: Containers won't start
```bash
# Check Docker status
docker ps

# View container logs
docker-compose logs

# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

**Issue**: Permission denied
```bash
# Run with sudo (Linux/Mac)
sudo docker-compose up -d
```

### Database Issues

**Issue**: PostgreSQL connection failed
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check connection string in .env
POSTGRES_URL=postgresql://phantom_user:phantom_password@localhost:5432/phantom_mind
```

### WebSocket Connection Failed

**Issue**: WebSocket not connecting
```bash
# Check WebSocket URL in frontend
VITE_WS_URL=ws://localhost:8000

# Ensure backend is running
curl http://localhost:8000/health
```

## Configuration

### Environment Variables

Key variables in `.env`:
- `CLAUDE_API_KEY`: Claude API key for AI features
- `REDIS_URL`: Redis connection string
- `POSTGRES_URL`: PostgreSQL connection string
- `TEMPORAL_DELAY_SECONDS`: Temporal delay duration (default: 480)
- `MAX_CONCURRENT_ATTACKERS`: Max concurrent attackers (default: 100)

### Layer Toggles

Enable/disable specific layers:
- `ENABLE_SCHRODINGER`: Layer 1 (default: true)
- `ENABLE_PSYCHOGRAPHIC`: Layer 2 (default: true)
- `ENABLE_TEMPORAL`: Layer 3 (default: true)
- `ENABLE_PREDICTIVE`: Layer 4 (default: true)
- `ENABLE_AI_VS_AI`: Layer 5 (default: true)
- `ENABLE_BRAIN`: Claude AI Brain (default: true)

### Processing Intervals

Adjust layer processing intervals:
- `NETWORK_PROCESSING_INTERVAL`: 0.1s
- `PROFILING_INTERVAL`: 1.0s
- `TEMPORAL_PROCESSING_INTERVAL`: 0.5s
- `PREDICTION_INTERVAL`: 2.0s
- `AI_BATTLE_INTERVAL`: 5.0s
- `BRAIN_ANALYSIS_INTERVAL`: 10.0s

## Production Deployment

### Security Considerations

1. **Authentication**: Implement proper authentication for production
2. **HTTPS**: Use HTTPS for all communications
3. **WSS**: Use secure WebSocket (WSS)
4. **Firewall**: Configure firewall rules
5. **Secrets**: Use secret management (e.g., HashiCorp Vault)
6. **Monitoring**: Implement monitoring and alerting

### Performance Tuning

1. **Database**: Increase connection pool size
2. **Redis**: Increase max connections
3. **Workers**: Use multiple worker processes with Gunicorn
4. **Caching**: Enable Redis caching for frequently accessed data
5. **Load Balancing**: Use load balancer for multiple instances

### Backup Strategy

1. **Database**: Regular PostgreSQL backups
2. **Redis**: Enable Redis persistence
3. **Logs**: Centralized log aggregation
4. **Configuration**: Version control configuration

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the architecture documentation
3. Check the API reference
4. Consult the ethical use guidelines

## Next Steps

After successful installation:
1. Run the simulation to test the system
2. Review the dashboard at http://localhost:3000
3. Explore the API documentation at http://localhost:8000/docs
4. Read the architecture documentation
5. Configure for your specific use case

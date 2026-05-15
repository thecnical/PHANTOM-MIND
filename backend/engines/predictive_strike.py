"""
PHANTOM MIND v2.0 - Layer 4: Predictive Strike Engine
3-moves-ahead attack prediction.
Auto-generates honeytokens (fake credentials/data).
Plants breadcrumbs to expose attacker infrastructure.
Extracts attacker IPs, domains, and tool signatures.
"""

import asyncio
import logging
import random
import string
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PredictiveStrike:
    """
    Layer 4: Predictive Strike Engine
    - 3-moves-ahead attack prediction
    - Auto-generates honeytokens (fake credentials/data)
    - Plants breadcrumbs to expose attacker infrastructure
    - Extracts attacker IPs, domains, and tool signatures
    """
    
    ACTION_TYPES = [
        'port_scan', 'service_probe', 'vulnerability_scan',
        'exploit_attempt', 'lateral_movement', 'persistence',
        'privilege_escalation', 'data_exfiltration', 'c2_communication'
    ]
    
    HONEYTOKEN_TYPES = [
        'api_key', 'database_credential', 'ssh_key',
        'aws_key', 'cookie', 'jwt_token'
    ]
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.predictions: Dict[str, Dict[str, Any]] = {}
        self.honeytokens: Dict[str, Dict[str, Any]] = {}
        self.breadcrumbs: Dict[str, Dict[str, Any]] = {}
        self.attacker_infrastructure: Dict[str, Dict[str, Any]] = {}
        self.false_intelligence: Dict[str, List[Dict[str, Any]]] = {}
        self.system_metrics = {
            'predictions_generated': 0,
            'honeytokens_generated': 0,
            'breadcrumbs_planted': 0,
            'infrastructure_extracted': 0
        }
    
    async def start(self):
        """Start the Predictive Strike engine"""
        logger.info("Starting Predictive Strike Engine")
        self.running = True
        await self._generate_initial_honeytokens()
        logger.info("Predictive Strike Engine started")
    
    async def stop(self):
        """Stop the Predictive Strike engine"""
        logger.info("Stopping Predictive Strike Engine")
        self.running = False
        logger.info("Predictive Strike Engine stopped")
    
    async def _generate_initial_honeytokens(self):
        """Generate initial set of honeytokens"""
        for i in range(self.config.HONEYTOKEN_COUNT):
            token_id = f"honey_{i}"
            token = await self._generate_honeytoken(token_id)
            self.honeytokens[token_id] = token
        
        self.system_metrics['honeytokens_generated'] = self.config.HONEYTOKEN_COUNT
        logger.info(f"Generated {self.config.HONEYTOKEN_COUNT} initial honeytokens")
    
    async def predict_next_actions(self, attacker_id: str, profile: Dict[str, Any], temporal_status: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict next 3 actions for an attacker
        Returns predictions with confidence scores
        """
        if not self.running:
            return {'error': 'not_running'}
        
        # Get attacker history
        classification = profile.get('classification', 'UNKNOWN')
        timing_pattern = profile.get('timing_pattern', 'unknown')
        tools = profile.get('tool_signatures', [])
        
        # Generate predictions based on classification
        predictions = self._generate_predictions(classification, timing_pattern, tools)
        
        # Filter by minimum confidence
        filtered_predictions = [
            p for p in predictions 
            if p['confidence'] >= self.config.MIN_PREDICTION_CONFIDENCE
        ][:self.config.TOP_N_PREDICTIONS]
        
        prediction_data = {
            'attacker_id': attacker_id,
            'predictions': filtered_predictions,
            'classification': classification,
            'generated_at': datetime.now().isoformat(),
            'horizon_minutes': self.config.PREDICTION_HORIZON_MINUTES
        }
        
        self.predictions[attacker_id] = prediction_data
        self.system_metrics['predictions_generated'] += 1
        
        return prediction_data
    
    def _generate_predictions(self, classification: str, timing_pattern: str, tools: List[str]) -> List[Dict[str, Any]]:
        """Generate predictions based on attacker characteristics"""
        predictions = []
        
        # Define prediction patterns for each classification
        patterns = {
            'SCRIPT_KIDDIE': [
                {'action': 'random_port_scan', 'confidence': 0.85},
                {'action': 'vulnerability_scan', 'confidence': 0.70},
                {'action': 'exploit_attempt', 'confidence': 0.60}
            ],
            'APT_AGENT': [
                {'action': 'lateral_movement', 'confidence': 0.75},
                {'action': 'persistence', 'confidence': 0.80},
                {'action': 'data_exfiltration', 'confidence': 0.70}
            ],
            'INSIDER_THREAT': [
                {'action': 'data_access', 'confidence': 0.85},
                {'action': 'privilege_escalation', 'confidence': 0.75},
                {'action': 'data_exfiltration', 'confidence': 0.65}
            ],
            'AI_POWERED_BOT': [
                {'action': 'automated_exploit', 'confidence': 0.90},
                {'action': 'c2_communication', 'confidence': 0.85},
                {'action': 'lateral_movement', 'confidence': 0.75}
            ],
            'UNKNOWN': [
                {'action': 'reconnaissance', 'confidence': 0.60},
                {'action': 'probe', 'confidence': 0.55},
                {'action': 'scan', 'confidence': 0.50}
            ]
        }
        
        base_predictions = patterns.get(classification, patterns['UNKNOWN'])
        
        # Adjust confidence based on timing pattern
        timing_adjustment = {
            'consistent': 0.10,  # AI-like = higher confidence
            'variable': 0.0,      # Human-like = no adjustment
            'moderate': 0.05,     # Mixed = slight adjustment
            'unknown': -0.10      # Unknown = lower confidence
        }
        
        adjustment = timing_adjustment.get(timing_pattern, 0.0)
        
        for pred in base_predictions:
            adjusted_confidence = min(1.0, max(0.0, pred['confidence'] + adjustment))
            predictions.append({
                'action': pred['action'],
                'confidence': adjusted_confidence,
                'reasoning': self._generate_reasoning(pred['action'], classification, timing_pattern)
            })
        
        return predictions
    
    def _generate_reasoning(self, action: str, classification: str, timing_pattern: str) -> str:
        """Generate reasoning for a prediction"""
        reasoning_templates = {
            'SCRIPT_KIDDIE': f"{classification} typically performs {action} with low sophistication",
            'APT_AGENT': f"{classification} methodically executes {action} as part of kill chain",
            'INSIDER_THREAT': f"{classification} with valid access may attempt {action}",
            'AI_POWERED_BOT': f"{classification} with {timing_pattern} timing likely to execute {action}",
            'UNKNOWN': f"Pattern suggests possible {action} based on behavior"
        }
        
        return reasoning_templates.get(classification, reasoning_templates['UNKNOWN'])
    
    async def _generate_honeytoken(self, token_id: str) -> Dict[str, Any]:
        """Generate a honeytoken"""
        token_type = random.choice(self.HONEYTOKEN_TYPES)
        
        if token_type == 'api_key':
            value = f"sk-{random.choices(string.ascii_letters + string.digits, k=32)}"
        elif token_type == 'database_credential':
            username = ''.join(random.choices(string.ascii_lowercase, k=8))
            password = ''.join(random.choices(string.ascii_letters + string.digits, k=16))
            value = f"{username}:{password}"
        elif token_type == 'ssh_key':
            value = f"ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQC{random.choices(string.ascii_letters + string.digits, k=100)}"
        elif token_type == 'aws_key':
            access_key = f"AKIA{random.choices(string.ascii_uppercase + string.digits, k=16)}"
            secret_key = ''.join(random.choices(string.ascii_letters + string.digits, k=32))
            value = f"{access_key}:{secret_key}"
        elif token_type == 'cookie':
            value = ''.join(random.choices(string.ascii_letters + string.digits, k=64))
        elif token_type == 'jwt_token':
            header = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
            payload = random.choices(string.ascii_letters + string.digits, k=100)
            signature = ''.join(random.choices(string.ascii_letters + string.digits, k=64))
            value = f"{header}.{payload}.{signature}"
        else:
            value = ''.join(random.choices(string.ascii_letters + string.digits, k=32))
        
        honeytoken = {
            'token_id': token_id,
            'type': token_type,
            'value': value,
            'created_at': datetime.now().isoformat(),
            'used': False,
            'triggered_at': None,
            'location': random.choice(['/etc/secrets', '/var/config', '/home/user/.ssh', '/tmp'])
        }
        
        return honeytoken
    
    async def generate_honeytoken(self, token_id: Optional[str] = None) -> Dict[str, Any]:
        """Generate a new honeytoken"""
        if token_id is None:
            token_id = f"honey_{random.randint(1000, 9999)}"
        
        honeytoken = await self._generate_honeytoken(token_id)
        self.honeytokens[token_id] = honeytoken
        self.system_metrics['honeytokens_generated'] += 1
        
        logger.info(f"Generated honeytoken {token_id}")
        return honeytoken
    
    async def plant_breadcrumb(self, attacker_id: str, breadcrumb_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Plant a breadcrumb to expose attacker infrastructure
        """
        breadcrumb_id = f"crumb_{random.randint(1000, 9999)}"
        
        if breadcrumb_data is None:
            breadcrumb_data = {
                'type': 'fake_file',
                'path': f'/tmp/{random.choices(string.ascii_lowercase, k=8)}.txt',
                'content': 'fake data'
            }
        
        breadcrumb = {
            'breadcrumb_id': breadcrumb_id,
            'attacker_id': attacker_id,
            'data': breadcrumb_data,
            'planted_at': datetime.now().isoformat(),
            'triggered': False,
            'triggered_at': None
        }
        
        self.breadcrumbs[breadcrumb_id] = breadcrumb
        self.system_metrics['breadcrumbs_planted'] += 1
        
        logger.info(f"Planted breadcrumb {breadcrumb_id} for attacker {attacker_id}")
        return breadcrumb
    
    async def extract_infrastructure(self, attacker_id: str, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract attacker infrastructure from action data
        """
        if attacker_id not in self.attacker_infrastructure:
            self.attacker_infrastructure[attacker_id] = {
                'ips': set(),
                'domains': set(),
                'tools': set(),
                'user_agents': set(),
                'first_seen': datetime.now().isoformat(),
                'last_seen': None
            }
        
        infra = self.attacker_infrastructure[attacker_id]
        infra['last_seen'] = datetime.now().isoformat()
        
        # Extract IP addresses
        if 'ip' in action_data:
            infra['ips'].add(action_data['ip'])
        
        # Extract domains
        if 'target' in action_data and '.' in action_data['target']:
            infra['domains'].add(action_data['target'].split(':')[0])
        
        # Extract tools
        if 'tool' in action_data:
            infra['tools'].add(action_data['tool'])
        
        # Extract user agents
        if 'user_agent' in action_data:
            infra['user_agents'].add(action_data['user_agent'])
        
        self.system_metrics['infrastructure_extracted'] += 1
        
        return {
            'attacker_id': attacker_id,
            'ips': list(infra['ips']),
            'domains': list(infra['domains']),
            'tools': list(infra['tools']),
            'user_agents': list(infra['user_agents']),
            'first_seen': infra['first_seen'],
            'last_seen': infra['last_seen']
        }
    
    async def inject_false_intelligence(self, attacker_id: str, intelligence_type: str) -> Dict[str, Any]:
        """
        Inject false intelligence to confuse attacker
        """
        if attacker_id not in self.false_intelligence:
            self.false_intelligence[attacker_id] = []
        
        intelligence = {
            'type': intelligence_type,
            'content': self._generate_false_intelligence(intelligence_type),
            'injected_at': datetime.now().isoformat(),
            'detected_access': False
        }
        
        self.false_intelligence[attacker_id].append(intelligence)
        
        logger.info(f"Injected false intelligence for attacker {attacker_id}: {intelligence_type}")
        return intelligence
    
    def _generate_false_intelligence(self, intel_type: str) -> str:
        """Generate false intelligence content"""
        templates = {
            'fake_network': "Network: 10.0.0.0/24, Gateway: 10.0.0.1, DNS: 10.0.0.2",
            'fake_users': "Users: admin, user1, user2, guest - all with default passwords",
            'fake_services': "Services: SSH(22), HTTP(80), HTTPS(443), MySQL(3306)",
            'fake_data': "Database: customer_data, credentials: admin/password123"
        }
        
        return templates.get(intel_type, "False intelligence data")
    
    async def initiate_ai_battle(self, attacker_id: str) -> Dict[str, Any]:
        """
        Initiate AI battle against attacker AI
        """
        battle_id = f"battle_{random.randint(1000, 9999)}"
        
        battle = {
            'battle_id': battle_id,
            'attacker_id': attacker_id,
            'started_at': datetime.now().isoformat(),
            'rounds': self.config.AI_BATTLE_ROUNDS,
            'current_round': 0,
            'defender_wins': 0,
            'attacker_wins': 0,
            'status': 'initiated'
        }
        
        return battle
    
    def get_honeytokens(self) -> Dict[str, Dict[str, Any]]:
        """Get all honeytokens"""
        return self.honeytokens
    
    def get_breadcrumbs(self) -> Dict[str, Dict[str, Any]]:
        """Get all breadcrumbs"""
        return self.breadcrumbs
    
    def get_infrastructure(self, attacker_id: str) -> Optional[Dict[str, Any]]:
        """Get infrastructure for specific attacker"""
        if attacker_id in self.attacker_infrastructure:
            infra = self.attacker_infrastructure[attacker_id]
            return {
                'attacker_id': attacker_id,
                'ips': list(infra['ips']),
                'domains': list(infra['domains']),
                'tools': list(infra['tools']),
                'user_agents': list(infra['user_agents']),
                'first_seen': infra['first_seen'],
                'last_seen': infra['last_seen']
            }
        return None
    
    def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        return self.system_metrics
    
    def reset_attacker(self, attacker_id: str):
        """Reset attacker data"""
        if attacker_id in self.predictions:
            del self.predictions[attacker_id]
        if attacker_id in self.attacker_infrastructure:
            del self.attacker_infrastructure[attacker_id]
        if attacker_id in self.false_intelligence:
            del self.false_intelligence[attacker_id]

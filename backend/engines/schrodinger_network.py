"""
PHANTOM MIND v2.0 - Layer 1: Schrödinger Network Engine
Creates simultaneous real and fake network environments.
Dynamically swaps between real/phantom responses based on attacker behavior.
Built with Python + Scapy.
"""

import asyncio
import logging
import random
from datetime import datetime
from typing import Dict, Any, Optional
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SchrodingerNetwork:
    """
    Layer 1: Schrödinger Network Engine
    - Creates simultaneous real and fake network environments
    - Dynamically swaps between real/phantom responses based on attacker behavior
    - Implements dynamic port/service mimicry
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.network_state = {
            'real': {},
            'phantom': {},
            'current_mode': 'real',  # real or phantom
            'swap_count': 0,
            'last_swap_time': None
        }
        self.attackers: Dict[str, Dict[str, Any]] = {}
        self.interaction_log = []
        self.attacker_scores: Dict[str, float] = {}
        
    async def start(self):
        """Start the Schrödinger Network engine"""
        logger.info("Starting Schrödinger Network Engine")
        self.running = True
        await self._initialize_network_states()
        logger.info("Schrödinger Network Engine started")
    
    async def stop(self):
        """Stop the Schrödinger Network engine"""
        logger.info("Stopping Schrödinger Network Engine")
        self.running = False
        logger.info("Schrödinger Network Engine stopped")
    
    async def _initialize_network_states(self):
        """Initialize real and phantom network states"""
        self.network_state['real'] = {
            'ports': list(range(1, 65536)),
            'services': {},
            'responses': {}
        }
        
        self.network_state['phantom'] = {
            'ports': self.config.FAKE_PORTS,
            'services': self.config.FAKE_SERVICES.copy(),
            'responses': {}
        }
        
        # Generate fake responses for phantom services
        for port, service in self.config.FAKE_SERVICES.items():
            self.network_state['phantom']['responses'][port] = self._generate_fake_response(service)
    
    def _generate_fake_response(self, service: str) -> str:
        """Generate a fake response for a service"""
        responses = {
            'SSH': b'SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.1\r\n',
            'HTTP': b'HTTP/1.1 200 OK\r\nServer: nginx/1.18.0\r\nContent-Type: text/html\r\n\r\n<html><body>Welcome</body></html>\r\n',
            'HTTPS': b'HTTP/1.1 200 OK\r\nServer: nginx/1.18.0\r\nContent-Type: text/html\r\n\r\n<html><body>Secure</body></html>\r\n',
            'RDP': b'\x03\x00\x00\x13\x0e\xe0\x00\x00\x00\x00\x00\x01\x00\x08\x00\x03\x00\x00\x00',
            'HTTP-Alt': b'HTTP/1.1 200 OK\r\nServer: Apache/2.4.41\r\nContent-Type: text/html\r\n\r\n<html><body>Alt</body></html>\r\n'
        }
        return responses.get(service, b'Service Unavailable\r\n')
    
    async def process_traffic(self) -> Optional[Dict[str, Any]]:
        """Process network traffic and update attacker data"""
        if not self.running:
            return None
        
        # Simulate traffic processing (in real implementation, this would use Scapy)
        # For now, return current network state
        return {
            'state': self.network_state,
            'attackers': self.attackers,
            'interaction_count': len(self.interaction_log),
            'timestamp': datetime.now().isoformat()
        }
    
    async def handle_request(self, attacker_id: str, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle a request from an attacker
        Returns either real or phantom response based on current mode
        """
        if attacker_id not in self.attackers:
            self.attackers[attacker_id] = {
                'first_seen': datetime.now().isoformat(),
                'request_count': 0,
                'last_request': None,
                'ip': request_data.get('ip', 'unknown'),
                'score': 0.0
            }
            self.attacker_scores[attacker_id] = 0.0
        
        attacker = self.attackers[attacker_id]
        attacker['request_count'] += 1
        attacker['last_request'] = datetime.now().isoformat()
        
        # Log interaction
        interaction = {
            'timestamp': datetime.now().isoformat(),
            'attacker_id': attacker_id,
            'request_type': request_data.get('type', 'unknown'),
            'mode': self.network_state['current_mode']
        }
        self.interaction_log.append(interaction)
        
        # Determine if we should swap modes
        await self._evaluate_swap(attacker_id, request_data)
        
        # Generate response based on current mode
        if self.network_state['current_mode'] == 'phantom':
            response = self._generate_phantom_response(request_data)
            attacker['score'] += 0.1  # Increase score for seeing phantom
        else:
            response = self._generate_real_response(request_data)
        
        self.attacker_scores[attacker_id] = attacker['score']
        
        return {
            'response': response,
            'mode': self.network_state['current_mode'],
            'attacker_score': attacker['score']
        }
    
    def _generate_phantom_response(self, request_data: Dict[str, Any]) -> bytes:
        """Generate a phantom (fake) response"""
        port = request_data.get('port', 80)
        service = self.network_state['phantom']['services'].get(port, 'HTTP')
        return self.network_state['phantom']['responses'].get(port, b'Service Unavailable\r\n')
    
    def _generate_real_response(self, request_data: Dict[str, Any]) -> bytes:
        """Generate a real response (would be actual system response in production)"""
        # In production, this would forward to actual system
        return b'Processing real request\r\n'
    
    async def _evaluate_swap(self, attacker_id: str, request_data: Dict[str, Any]):
        """
        Evaluate if we should swap between real and phantom modes
        Swap based on attacker behavior, score, and timing
        """
        attacker = self.attackers.get(attacker_id, {})
        score = self.attacker_scores.get(attacker_id, 0.0)
        
        # Swap conditions:
        # 1. If attacker score crosses threshold
        # 2. If request pattern changes
        # 3. Random chance to confuse attacker
        
        should_swap = False
        
        # Condition 1: Score threshold
        if score > 5.0 and self.network_state['current_mode'] == 'real':
            should_swap = True
        elif score < 3.0 and self.network_state['current_mode'] == 'phantom':
            should_swap = True
        
        # Condition 2: Random chance (10%)
        if random.random() < 0.1:
            should_swap = True
        
        if should_swap:
            await self._swap_mode()
    
    async def _swap_mode(self):
        """Swap between real and phantom modes"""
        old_mode = self.network_state['current_mode']
        new_mode = 'phantom' if old_mode == 'real' else 'real'
        
        self.network_state['current_mode'] = new_mode
        self.network_state['swap_count'] += 1
        self.network_state['last_swap_time'] = datetime.now().isoformat()
        
        logger.info(f"Swapped from {old_mode} to {new_mode} mode")
    
    def get_network_status(self) -> Dict[str, Any]:
        """Get current network status"""
        return {
            'current_mode': self.network_state['current_mode'],
            'swap_count': self.network_state['swap_count'],
            'last_swap_time': self.network_state['last_swap_time'],
            'active_attackers': len(self.attackers),
            'total_interactions': len(self.interaction_log),
            'attacker_scores': self.attacker_scores
        }
    
    def reset_attacker(self, attacker_id: str):
        """Reset attacker data"""
        if attacker_id in self.attackers:
            del self.attackers[attacker_id]
        if attacker_id in self.attacker_scores:
            del self.attacker_scores[attacker_id]
        
        # Remove interactions for this attacker
        self.interaction_log = [
            i for i in self.interaction_log 
            if i['attacker_id'] != attacker_id
        ]

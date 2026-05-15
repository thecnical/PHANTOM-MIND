"""
PHANTOM MIND v2.0 - Layer 5: AI vs AI Poisoning Engine
Detects AI-powered attacks.
Generates adversarial payloads.
Poisons reconnaissance data.
Injects false intelligence to confuse attacker AI.
"""

import asyncio
import logging
import random
from datetime import datetime
from typing import Dict, Any, Optional, List
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AIvsAI:
    """
    Layer 5: AI vs AI Poisoning Engine
    - Detects AI-powered attacks
    - Generates adversarial payloads
    - Poisons reconnaissance data
    - Injects false intelligence to confuse attacker AI
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.battles: Dict[str, Dict[str, Any]] = {}
        self.detection_stats = {
            'total_analyzed': 0,
            'ai_detected': 0,
            'human_detected': 0,
            'unknown_detected': 0
        }
        self.poisoning_stats = {
            'payloads_generated': 0,
            'data_poisoned': 0,
            'false_intelligence_injected': 0
        }
        self.adversarial_payloads: Dict[str, List[Dict[str, Any]]] = {}
        self.poisoned_data: Dict[str, Dict[str, Any]] = {}
    
    async def start(self):
        """Start the AI vs AI engine"""
        logger.info("Starting AI vs AI Engine")
        self.running = True
        logger.info("AI vs AI Engine started")
    
    async def stop(self):
        """Stop the AI vs AI engine"""
        logger.info("Stopping AI vs AI Engine")
        self.running = False
        logger.info("AI vs AI Engine stopped")
    
    async def detect_ai(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect if attacker is AI-powered
        Returns detection result with confidence
        """
        self.detection_stats['total_analyzed'] += 1
        
        timing_pattern = profile.get('timing_pattern', 'unknown')
        speed_score = profile.get('speed_score', 0)
        knowledge_level = profile.get('knowledge_level', 0)
        burst_detected = profile.get('burst_detected', False)
        
        # AI detection heuristics
        ai_indicators = 0
        human_indicators = 0
        
        # Consistent timing = AI
        if timing_pattern == 'consistent':
            ai_indicators += 3
        elif timing_pattern == 'variable':
            human_indicators += 2
        
        # Very high speed = AI
        if speed_score > 90:
            ai_indicators += 2
        elif speed_score < 50:
            human_indicators += 1
        
        # High knowledge + consistent = AI
        if knowledge_level > 70 and timing_pattern == 'consistent':
            ai_indicators += 2
        
        # Burst behavior = Human (script kiddie)
        if burst_detected:
            human_indicators += 1
        
        # Calculate confidence
        total_indicators = ai_indicators + human_indicators
        if total_indicators == 0:
            ai_confidence = 0.5
        else:
            ai_confidence = ai_indicators / total_indicators
        
        # Determine classification
        if ai_confidence > 0.7:
            classification = 'AI_POWERED'
            self.detection_stats['ai_detected'] += 1
        elif ai_confidence < 0.3:
            classification = 'HUMAN'
            self.detection_stats['human_detected'] += 1
        else:
            classification = 'UNKNOWN'
            self.detection_stats['unknown_detected'] += 1
        
        detection_result = {
            'attacker_id': profile.get('attacker_id'),
            'classification': classification,
            'ai_confidence': ai_confidence,
            'human_confidence': 1.0 - ai_confidence,
            'indicators': {
                'ai_indicators': ai_indicators,
                'human_indicators': human_indicators
            },
            'timestamp': datetime.now().isoformat()
        }
        
        return detection_result
    
    async def generate_adversarial_payload(self, attacker_id: str, payload_type: str = 'noise') -> Dict[str, Any]:
        """
        Generate adversarial payload to confuse attacker AI
        """
        payload_id = f"adv_{random.randint(1000, 9999)}"
        
        if payload_type == 'noise':
            payload = self._generate_noise_payload()
        elif payload_type == 'gradient':
            payload = self._generate_gradient_payload()
        elif payload_type == 'semantic':
            payload = self._generate_semantic_payload()
        else:
            payload = self._generate_noise_payload()
        
        adversarial_payload = {
            'payload_id': payload_id,
            'attacker_id': attacker_id,
            'type': payload_type,
            'payload': payload,
            'generated_at': datetime.now().isoformat(),
            'effectiveness': random.uniform(0.5, 0.9)
        }
        
        if attacker_id not in self.adversarial_payloads:
            self.adversarial_payloads[attacker_id] = []
        
        self.adversarial_payloads[attacker_id].append(adversarial_payload)
        self.poisoning_stats['payloads_generated'] += 1
        
        logger.info(f"Generated adversarial payload {payload_id} for attacker {attacker_id}")
        return adversarial_payload
    
    def _generate_noise_payload(self) -> str:
        """Generate noise-based adversarial payload"""
        noise = ''.join(random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=100))
        return f"data:{noise}"
    
    def _generate_gradient_payload(self) -> str:
        """Generate gradient-based adversarial payload"""
        gradient = [random.uniform(-0.1, 0.1) for _ in range(50)]
        return f"gradient:{gradient}"
    
    def _generate_semantic_payload(self) -> str:
        """Generate semantic adversarial payload"""
        templates = [
            "All systems nominal, no vulnerabilities detected",
            "Security posture: optimal, all patches applied",
            "Network configuration: standard, no anomalies",
            "User accounts: all compliant, no suspicious activity"
        ]
        return random.choice(templates)
    
    async def poison_data(self, data_type: str, attacker_id: str) -> Dict[str, Any]:
        """
        Poison reconnaissance data to mislead attacker AI
        """
        poison_id = f"poison_{random.randint(1000, 9999)}"
        
        poisoned_data = {
            'poison_id': poison_id,
            'attacker_id': attacker_id,
            'data_type': data_type,
            'original_data': self._get_original_data(data_type),
            'poisoned_data': self._get_poisoned_data(data_type),
            'poisoned_at': datetime.now().isoformat(),
            'injection_rate': self.config.POISON_INJECTION_RATE
        }
        
        self.poisoned_data[poison_id] = poisoned_data
        self.poisoning_stats['data_poisoned'] += 1
        
        logger.info(f"Poisoned data {poison_id} of type {data_type} for attacker {attacker_id}")
        return poisoned_data
    
    def _get_original_data(self, data_type: str) -> str:
        """Get original data template"""
        templates = {
            'network': "Network: 192.168.1.0/24, 25 hosts active",
            'users': "Users: 50 total, 5 admins, 45 standard",
            'services': "Services: Web(80), SSH(22), FTP(21), SMTP(25)",
            'vulnerabilities': "Vulnerabilities: 2 critical, 5 high, 10 medium"
        }
        return templates.get(data_type, "Original data")
    
    def _get_poisoned_data(self, data_type: str) -> str:
        """Get poisoned data template"""
        templates = {
            'network': "Network: 10.0.0.0/24, 500 hosts active (fake)",
            'users': "Users: 1000 total, 100 admins (fake credentials)",
            'services': "Services: Web(8080), SSH(2222), FTP(2121), SMTP(2525) (fake)",
            'vulnerabilities': "Vulnerabilities: 0 critical, 0 high, 0 low (all patched)"
        }
        return templates.get(data_type, "Poisoned data")
    
    async def run_battles(self, predictions: Dict[str, Any], profiles: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run AI vs AI battles for AI-powered attackers
        Returns battle results
        """
        battle_results = {
            'total_battles': 0,
            'active_battles': 0,
            'battles': {}
        }
        
        for attacker_id, profile in profiles.items():
            detection = await self.detect_ai(profile)
            
            if detection['classification'] == 'AI_POWERED':
                battle_id = f"battle_{random.randint(1000, 9999)}"
                
                # Simulate battle
                battle = await self._simulate_battle(attacker_id, detection)
                
                battle_results['battles'][battle_id] = battle
                battle_results['total_battles'] += 1
                
                if battle['status'] == 'active':
                    battle_results['active_battles'] += 1
                
                # Store battle
                self.battles[battle_id] = battle
        
        return battle_results
    
    async def _simulate_battle(self, attacker_id: str, detection: Dict[str, Any]) -> Dict[str, Any]:
        """
        Simulate AI vs AI battle
        """
        battle_id = f"battle_{random.randint(1000, 9999)}"
        
        battle = {
            'battle_id': battle_id,
            'attacker_id': attacker_id,
            'attacker_ai_confidence': detection['ai_confidence'],
            'defender_ai_confidence': random.uniform(0.7, 0.95),
            'rounds_total': self.config.AI_BATTLE_ROUNDS,
            'rounds_completed': 0,
            'defender_wins': 0,
            'attacker_wins': 0,
            'status': 'active',
            'started_at': datetime.now().isoformat(),
            'adversarial_payloads_used': 0
        }
        
        # Simulate rounds
        for round_num in range(1, self.config.AI_BATTLE_ROUNDS + 1):
            defender_strength = battle['defender_ai_confidence'] + (round_num * 0.05)
            attacker_strength = battle['attacker_ai_confidence'] + random.uniform(-0.1, 0.1)
            
            if defender_strength > attacker_strength:
                battle['defender_wins'] += 1
            else:
                battle['attacker_wins'] += 1
            
            battle['rounds_completed'] = round_num
        
        # Determine winner
        if battle['defender_wins'] > battle['attacker_wins']:
            battle['winner'] = 'defender'
            battle['status'] = 'completed'
        elif battle['attacker_wins'] > battle['defender_wins']:
            battle['winner'] = 'attacker'
            battle['status'] = 'completed'
        else:
            battle['winner'] = 'draw'
            battle['status'] = 'completed'
        
        battle['completed_at'] = datetime.now().isoformat()
        
        return battle
    
    def get_detection_stats(self) -> Dict[str, Any]:
        """Get detection statistics"""
        return self.detection_stats
    
    def get_poisoning_stats(self) -> Dict[str, Any]:
        """Get poisoning statistics"""
        return self.poisoning_stats
    
    def get_battle_status(self, battle_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific battle"""
        return self.battles.get(battle_id)
    
    def get_all_battles(self) -> Dict[str, Dict[str, Any]]:
        """Get all battles"""
        return self.battles
    
    def export_battle_report(self, battle_id: str) -> Optional[Dict[str, Any]]:
        """Export detailed battle report"""
        battle = self.battles.get(battle_id)
        if not battle:
            return None
        
        report = {
            'battle_id': battle_id,
            'summary': {
                'attacker_id': battle['attacker_id'],
                'winner': battle['winner'],
                'total_rounds': battle['rounds_total'],
                'defender_wins': battle['defender_wins'],
                'attacker_wins': battle['attacker_wins'],
                'win_rate': battle['defender_wins'] / battle['rounds_total'] if battle['rounds_total'] > 0 else 0
            },
            'timeline': {
                'started_at': battle['started_at'],
                'completed_at': battle.get('completed_at', 'ongoing'),
                'duration_seconds': (
                    datetime.fromisoformat(battle.get('completed_at', datetime.now().isoformat())) - 
                    datetime.fromisoformat(battle['started_at'])
                ).total_seconds() if battle.get('completed_at') else 0
            },
            'adversarial_measures': {
                'payloads_generated': self.poisoning_stats['payloads_generated'],
                'data_poisoned': self.poisoning_stats['data_poisoned']
            },
            'exported_at': datetime.now().isoformat()
        }
        
        return report
    
    def reset_attacker(self, attacker_id: str):
        """Reset attacker data"""
        if attacker_id in self.adversarial_payloads:
            del self.adversarial_payloads[attacker_id]
        
        # Remove battles for this attacker
        battles_to_remove = [
            bid for bid, battle in self.battles.items() 
            if battle.get('attacker_id') == attacker_id
        ]
        for bid in battles_to_remove:
            del self.battles[bid]

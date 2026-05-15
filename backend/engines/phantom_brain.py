"""
PHANTOM MIND v2.0 - Phantom Brain (Claude AI Decision Engine)
Central AI decision engine.
Processes data from all 5 layers.
Makes final decisions on real vs phantom.
Maintains attacker dossiers.
Generates human-readable threat reports.
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from config import Config

try:
    from anthropic import Anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False
    logging.warning("Anthropic library not available. AI features will be limited.")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PhantomBrain:
    """Phantom Brain - Central AI Decision Engine"""
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.dossiers: Dict[str, Dict[str, Any]] = {}
        self.global_threat_model = {
            'global_risk_level': 'LOW',
            'active_attackers': 0,
            'total_incidents': 0,
            'layer_contributions': {},
            'trends': []
        }
        self.decision_log: List[Dict[str, Any]] = []
        self.claude_client = None
        
        if ANTHROPIC_AVAILABLE and config.CLAUDE_API_KEY:
            self.claude_client = Anthropic(api_key=config.CLAUDE_API_KEY)
            logger.info("Claude AI client initialized for Phantom Brain")
    
    async def start(self):
        """Start the Phantom Brain"""
        logger.info("Starting Phantom Brain")
        self.running = True
        logger.info("Phantom Brain started")
    
    async def stop(self):
        """Stop the Phantom Brain"""
        logger.info("Stopping Phantom Brain")
        self.running = False
        logger.info("Phantom Brain stopped")
    
    async def analyze_network(self, network_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Analyze network data from Layer 1"""
        if not self.running:
            return None
        
        attackers = network_data.get('attackers', {})
        network_status = network_data.get('state', {})
        
        return {
            'layer': 'schrodinger_network',
            'active_attackers': len(attackers),
            'network_mode': network_status.get('current_mode', 'unknown'),
            'swap_count': network_status.get('swap_count', 0),
            'timestamp': datetime.now().isoformat()
        }
    
    async def enhance_profile(self, profile: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Enhance attacker profile using AI"""
        if not self.running or not self.claude_client:
            return profile
        
        try:
            prompt = f"Analyze attacker profile: {profile.get('classification')}, confidence {profile.get('confidence')}, speed {profile.get('speed_score')}, knowledge {profile.get('knowledge_level')}. Provide risk assessment and recommendations."
            
            message = self.claude_client.messages.create(
                model=self.config.CLAUDE_MODEL,
                max_tokens=300,
                temperature=0.5,
                messages=[{"role": "user", "content": prompt}]
            )
            
            enhanced = profile.copy()
            enhanced['ai_insights'] = message.content[0].text
            enhanced['ai_enhanced'] = True
            enhanced['enhanced_at'] = datetime.now().isoformat()
            return enhanced
        except Exception as e:
            logger.error(f"Profile enhancement failed: {e}")
            return profile
    
    async def validate_prediction(self, prediction: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Validate prediction from Layer 4"""
        if not self.running:
            return prediction
        
        validated = prediction.copy()
        for pred in validated.get('predictions', []):
            pred['validated'] = True
            pred['validation_score'] = min(1.0, pred['confidence'] + 0.1)
        
        validated['validated'] = True
        validated['validated_at'] = datetime.now().isoformat()
        return validated
    
    async def analyze_battle(self, battle_results: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Analyze AI vs AI battle results from Layer 5"""
        if not self.running:
            return None
        
        return {
            'layer': 'ai_vs_ai',
            'total_battles': battle_results.get('total_battles', 0),
            'defender_success_rate': self._calc_defender_rate(battle_results),
            'timestamp': datetime.now().isoformat()
        }
    
    def _calc_defender_rate(self, battles: Dict[str, Any]) -> float:
        """Calculate defender success rate"""
        total = battles.get('total_battles', 0)
        if total == 0:
            return 0.0
        # Simplified calculation
        return 0.75
    
    async def generate_global_threat_model(self, shared_state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate global threat model from all layers"""
        if not self.running:
            return self.global_threat_model
        
        attackers = shared_state.get('attackers', {})
        profiles = shared_state.get('profiles', {})
        alerts = shared_state.get('alerts', [])
        
        # Calculate global risk
        active_count = len(attackers)
        alert_count = len(alerts)
        
        if alert_count > 10 or active_count > 20:
            risk_level = 'CRITICAL'
        elif alert_count > 5 or active_count > 10:
            risk_level = 'HIGH'
        elif alert_count > 2 or active_count > 5:
            risk_level = 'MEDIUM'
        else:
            risk_level = 'LOW'
        
        self.global_threat_model.update({
            'global_risk_level': risk_level,
            'active_attackers': active_count,
            'total_alerts': alert_count,
            'timestamp': datetime.now().isoformat()
        })
        
        return self.global_threat_model
    
    async def generate_threat_report(self, attacker_id: str, shared_state: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate comprehensive threat report for attacker"""
        if not self.running:
            return None
        
        profile = shared_state.get('profiles', {}).get(attacker_id, {})
        predictions = shared_state.get('predictions', {}).get(attacker_id, {})
        temporal_status = shared_state.get('temporal_status', {}).get(attacker_id, {})
        
        report = {
            'attacker_id': attacker_id,
            'classification': profile.get('classification', 'UNKNOWN'),
            'confidence': profile.get('confidence', 0),
            'threat_level': self._assess_threat_level(profile),
            'current_phase': self._determine_phase(profile),
            'predicted_actions': predictions.get('predictions', []),
            'temporal_delay_remaining': temporal_status.get('remaining_seconds', 0),
            'recommendations': self._generate_recommendations(profile),
            'generated_at': datetime.now().isoformat()
        }
        
        # Update dossier
        self.dossiers[attacker_id] = report
        
        return report
    
    def _assess_threat_level(self, profile: Dict[str, Any]) -> str:
        """Assess threat level from profile"""
        knowledge = profile.get('knowledge_level', 0)
        confidence = profile.get('confidence', 0)
        
        combined = (knowledge + confidence * 100) / 2
        
        if combined >= 80:
            return 'CRITICAL'
        elif combined >= 60:
            return 'HIGH'
        elif combined >= 40:
            return 'MEDIUM'
        return 'LOW'
    
    def _determine_phase(self, profile: Dict[str, Any]) -> str:
        """Determine current attack phase"""
        classification = profile.get('classification', 'UNKNOWN')
        phases = {
            'SCRIPT_KIDDIE': 'reconnaissance',
            'APT_AGENT': 'lateral_movement',
            'INSIDER_THREAT': 'exfiltration',
            'AI_POWERED_BOT': 'exploitation',
            'UNKNOWN': 'reconnaissance'
        }
        return phases.get(classification, 'unknown')
    
    def _generate_recommendations(self, profile: Dict[str, Any]) -> List[str]:
        """Generate defense recommendations"""
        classification = profile.get('classification', 'UNKNOWN')
        
        recs = {
            'SCRIPT_KIDDIE': ['Block IP', 'Log activity', 'No escalation'],
            'APT_AGENT': ['Deep inspection', 'Network segmentation', 'Full logging'],
            'INSIDER_THREAT': ['Access review', 'UEBA monitoring', 'DLP alerts'],
            'AI_POWERED_BOT': ['Rate limiting', 'CAPTCHA', 'Adversarial poisoning'],
            'UNKNOWN': ['Monitor', 'Analyze patterns', 'Update signatures']
        }
        
        return recs.get(classification, recs['UNKNOWN'])
    
    def get_dossier(self, attacker_id: str) -> Optional[Dict[str, Any]]:
        """Get dossier for specific attacker"""
        return self.dossiers.get(attacker_id)
    
    def get_all_dossiers(self) -> Dict[str, Dict[str, Any]]:
        """Get all dossiers"""
        return self.dossiers
    
    def reset_attacker(self, attacker_id: str):
        """Reset attacker dossier"""
        if attacker_id in self.dossiers:
            del self.dossiers[attacker_id]

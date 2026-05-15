"""
PHANTOM MIND v2.0 - Layer 2: Psychographic Profiler Engine
AI-powered attacker psychology analyzer.
Classifies attackers: Script Kiddie / APT Agent / Insider Threat / AI Bot.
Tracks speed, knowledge level, tool signatures, timing patterns.
"""

import asyncio
import logging
import random
from datetime import datetime, timedelta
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


class PsychographicProfiler:
    """
    Layer 2: Psychographic Profiler Engine
    - AI-powered attacker psychology analyzer
    - Classifies attackers by type
    - Tracks speed, knowledge level, tool signatures, timing patterns
    - Outputs confidence scores and counter-strategies
    """
    
    ATTACKER_TYPES = ['SCRIPT_KIDDIE', 'APT_AGENT', 'INSIDER_THREAT', 'AI_POWERED_BOT']
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.profiles: Dict[str, Dict[str, Any]] = {}
        self.tool_usage: Dict[str, Dict[str, int]] = {}
        self.timing_patterns: Dict[str, List[float]] = {}
        self.claude_client = None
        
        if ANTHROPIC_AVAILABLE and config.CLAUDE_API_KEY:
            self.claude_client = Anthropic(api_key=config.CLAUDE_API_KEY)
            logger.info("Claude AI client initialized for Psychographic Profiler")
    
    async def start(self):
        """Start the Psychographic Profiler engine"""
        logger.info("Starting Psychographic Profiler Engine")
        self.running = True
        logger.info("Psychographic Profiler Engine started")
    
    async def stop(self):
        """Stop the Psychographic Profiler engine"""
        logger.info("Stopping Psychographic Profiler Engine")
        self.running = False
        logger.info("Psychographic Profiler Engine stopped")
    
    async def profile_attacker(self, attacker_id: str, attacker_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Profile an attacker based on their actions and behavior
        Returns a profile with classification, confidence, and counter-strategies
        """
        if not self.running:
            return None
        
        # Initialize profile if not exists
        if attacker_id not in self.profiles:
            self.profiles[attacker_id] = {
                'attacker_id': attacker_id,
                'first_seen': datetime.now().isoformat(),
                'actions_analyzed': 0,
                'classification': 'UNKNOWN',
                'confidence': 0.0,
                'speed_score': 0.0,
                'knowledge_level': 0,
                'tool_signatures': [],
                'timing_pattern': 'unknown',
                'persistence_score': 0.0,
                'burst_detected': False,
                'counter_strategy': 'Monitor'
            }
            self.tool_usage[attacker_id] = {}
            self.timing_patterns[attacker_id] = []
        
        profile = self.profiles[attacker_id]
        
        # Analyze the action
        action_type = attacker_data.get('type', 'unknown')
        tool = attacker_data.get('tool', 'unknown')
        duration = attacker_data.get('duration', 0)
        success = attacker_data.get('success', True)
        payload_size = attacker_data.get('payload_size', 0)
        error_count = attacker_data.get('error_count', 0)
        
        # Update tool usage
        if tool != 'unknown':
            self.tool_usage[attacker_id][tool] = self.tool_usage[attacker_id].get(tool, 0) + 1
        
        # Update timing patterns
        if duration > 0:
            self.timing_patterns[attacker_id].append(duration)
            # Keep only last 50 timing samples
            if len(self.timing_patterns[attacker_id]) > 50:
                self.timing_patterns[attacker_id] = self.timing_patterns[attacker_id][-50:]
        
        # Calculate metrics
        profile['actions_analyzed'] += 1
        profile['speed_score'] = self._calculate_speed_score(self.timing_patterns[attacker_id])
        profile['knowledge_level'] = self._calculate_knowledge_level(self.tool_usage[attacker_id], error_count)
        profile['persistence_score'] = self._calculate_persistence_score(profile['actions_analyzed'])
        profile['burst_detected'] = self._detect_burst(self.timing_patterns[attacker_id])
        
        # Determine timing pattern
        profile['timing_pattern'] = self._classify_timing_pattern(self.timing_patterns[attacker_id])
        
        # Update tool signatures (top 3 tools)
        sorted_tools = sorted(self.tool_usage[attacker_id].items(), key=lambda x: x[1], reverse=True)
        profile['tool_signatures'] = [tool[0] for tool in sorted_tools[:3]]
        
        # Classify attacker
        classification, confidence = await self._classify_attacker(profile)
        profile['classification'] = classification
        profile['confidence'] = confidence
        
        # Generate counter-strategy
        profile['counter_strategy'] = self._generate_counter_strategy(classification, profile)
        
        # Update timestamp
        profile['last_updated'] = datetime.now().isoformat()
        
        return profile
    
    def _calculate_speed_score(self, timings: List[float]) -> float:
        """Calculate speed score based on action timing"""
        if not timings:
            return 0.0
        
        avg_duration = sum(timings) / len(timings)
        
        # Faster actions = higher speed score (0-100)
        # < 2 seconds = 100, > 30 seconds = 0
        if avg_duration < 2:
            return 100.0
        elif avg_duration > 30:
            return 0.0
        else:
            return 100.0 - (avg_duration - 2) * (100.0 / 28.0)
    
    def _calculate_knowledge_level(self, tool_usage: Dict[str, int], error_count: int) -> int:
        """Calculate knowledge level based on tool usage and errors"""
        if not tool_usage:
            return 0
        
        # More sophisticated tools = higher knowledge
        tool_scores = {
            'nmap': 30, 'masscan': 25, 'zenmap': 25,
            'metasploit': 50, 'burpsuite': 45, 'sqlmap': 40,
            'hydra': 35, 'john': 35, 'hashcat': 40,
            'curl': 10, 'wget': 10, 'nc': 15, 'dig': 15,
            'custom': 60, 'unknown': 5
        }
        
        max_score = 100
        tool_score = 0
        
        for tool, count in tool_usage.items():
            base_score = tool_scores.get(tool, 10)
            tool_score += base_score * min(count, 5)  # Cap at 5 uses per tool
        
        # Penalty for errors
        error_penalty = min(error_count * 5, 50)
        
        knowledge = min(max(0, tool_score - error_penalty), max_score)
        return int(knowledge)
    
    def _calculate_persistence_score(self, action_count: int) -> float:
        """Calculate persistence score based on action count"""
        # More actions = higher persistence
        return min(action_count * 0.1, 100.0)
    
    def _detect_burst(self, timings: List[float]) -> bool:
        """Detect burst behavior (many fast actions in short time)"""
        if len(timings) < self.config.BURST_DETECTION_WINDOW:
            return False
        
        # Check last N actions
        recent_timings = timings[-self.config.BURST_DETECTION_WINDOW:]
        fast_actions = sum(1 for t in recent_timings if t < 3.0)
        
        return fast_actions >= self.config.BURST_THRESHOLD
    
    def _classify_timing_pattern(self, timings: List[float]) -> str:
        """Classify the timing pattern of actions"""
        if len(timings) < 5:
            return 'unknown'
        
        recent_timings = timings[-10:]
        avg = sum(recent_timings) / len(recent_timings)
        variance = sum((t - avg) ** 2 for t in recent_timings) / len(recent_timings)
        std_dev = variance ** 0.5
        
        # Low variance = consistent timing (likely AI or script)
        if std_dev < 0.5:
            return 'consistent'
        # High variance = human-like (variable timing)
        elif std_dev > 5.0:
            return 'variable'
        else:
            return 'moderate'
    
    async def _classify_attacker(self, profile: Dict[str, Any]) -> tuple[str, float]:
        """
        Classify attacker type using rules or AI
        Returns (classification, confidence)
        """
        speed = profile['speed_score']
        knowledge = profile['knowledge_level']
        timing = profile['timing_pattern']
        burst = profile['burst_detected']
        tools = profile['tool_signatures']
        
        # Rule-based classification
        if speed > 80 and burst and timing == 'variable':
            return ('SCRIPT_KIDDIE', 0.85)
        elif speed < 30 and knowledge > 60 and timing == 'moderate':
            return ('APT_AGENT', 0.80)
        elif knowledge > 70 and 'custom' in tools:
            return ('INSIDER_THREAT', 0.75)
        elif timing == 'consistent' and speed > 50:
            return ('AI_POWERED_BOT', 0.85)
        elif knowledge > 50 and timing == 'moderate':
            return ('APT_AGENT', 0.60)
        else:
            return ('UNKNOWN', 0.50)
        
        # AI-based classification (if Claude available)
        # if self.claude_client and profile['confidence'] < self.config.CLASSIFICATION_CONFIDENCE_THRESHOLD:
        #     classification, confidence = await self._ai_classify(profile)
        #     return (classification, confidence)
    
    async def _ai_classify(self, profile: Dict[str, Any]) -> tuple[str, float]:
        """Use Claude AI to classify attacker"""
        if not self.claude_client:
            return ('UNKNOWN', 0.5)
        
        try:
            prompt = f"""
            Analyze the following attacker profile and classify the attacker type.
            Possible types: SCRIPT_KIDDIE, APT_AGENT, INSIDER_THREAT, AI_POWERED_BOT
            
            Profile data:
            - Speed score: {profile['speed_score']}/100
            - Knowledge level: {profile['knowledge_level']}/100
            - Timing pattern: {profile['timing_pattern']}
            - Burst detected: {profile['burst_detected']}
            - Tool signatures: {profile['tool_signatures']}
            - Actions analyzed: {profile['actions_analyzed']}
            
            Respond with just the classification and confidence score (0-1) in format:
            CLASSIFICATION: [type]
            CONFIDENCE: [score]
            """
            
            message = self.claude_client.messages.create(
                model=self.config.CLAUDE_MODEL,
                max_tokens=100,
                temperature=0.3,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response = message.content[0].text
            
            # Parse response
            classification = 'UNKNOWN'
            confidence = 0.5
            
            for line in response.split('\n'):
                if line.startswith('CLASSIFICATION:'):
                    classification = line.split(':')[1].strip()
                elif line.startswith('CONFIDENCE:'):
                    confidence = float(line.split(':')[1].strip())
            
            return (classification, confidence)
            
        except Exception as e:
            logger.error(f"AI classification failed: {e}")
            return ('UNKNOWN', 0.5)
    
    def _generate_counter_strategy(self, classification: str, profile: Dict[str, Any]) -> str:
        """Generate counter-strategy based on classification"""
        strategies = {
            'SCRIPT_KIDDIE': 'Deploy honeypots, log all activity, no escalation',
            'APT_AGENT': 'Deep packet inspection, lateral movement detection, full logging',
            'INSIDER_THREAT': 'UEBA monitoring, access audit, data loss prevention',
            'AI_POWERED_BOT': 'Adversarial poisoning, rate limiting, CAPTCHA',
            'UNKNOWN': 'Standard monitoring, anomaly detection'
        }
        
        return strategies.get(classification, strategies['UNKNOWN'])
    
    def get_profile(self, attacker_id: str) -> Optional[Dict[str, Any]]:
        """Get profile for a specific attacker"""
        return self.profiles.get(attacker_id)
    
    def get_all_profiles(self) -> Dict[str, Dict[str, Any]]:
        """Get all profiles"""
        return self.profiles
    
    def reset_attacker(self, attacker_id: str):
        """Reset profile for a specific attacker"""
        if attacker_id in self.profiles:
            del self.profiles[attacker_id]
        if attacker_id in self.tool_usage:
            del self.tool_usage[attacker_id]
        if attacker_id in self.timing_patterns:
            del self.timing_patterns[attacker_id]

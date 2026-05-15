"""
PHANTOM MIND v2.0 - Layer 3: Temporal Delay Engine
Intercepts all attacker interactions.
Delays real processing by 8 minutes (480 seconds).
Serves frozen snapshots while analyzing in background.
Alerts defenders BEFORE attacks land.
"""

import asyncio
import logging
import random
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from collections import deque
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TemporalEngine:
    """
    Layer 3: Temporal Delay Engine
    - Intercepts all attacker interactions
    - Delays real processing by 8 minutes (480 seconds)
    - Serves frozen snapshots while analyzing in background
    - Alerts defenders BEFORE attacks land
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.snapshots: Dict[str, Dict[str, Any]] = {}
        self.request_queue: Dict[str, deque] = {}
        self.delayed_requests: Dict[str, List[Dict[str, Any]]] = {}
        self.background_tasks: Dict[str, asyncio.Task] = {}
        self.frozen_attackers: Dict[str, bool] = {}
        self.system_metrics = {
            'total_snapshots': 0,
            'active_delays': 0,
            'requests_processed': 0,
            'alerts_generated': 0
        }
    
    async def start(self):
        """Start the Temporal Engine"""
        logger.info("Starting Temporal Delay Engine")
        self.running = True
        await self._start_cleanup_task()
        logger.info("Temporal Delay Engine started")
    
    async def stop(self):
        """Stop the Temporal Engine"""
        logger.info("Stopping Temporal Delay Engine")
        self.running = False
        
        # Cancel all background tasks
        for task in self.background_tasks.values():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        
        logger.info("Temporal Delay Engine stopped")
    
    async def _start_cleanup_task(self):
        """Start background cleanup task for expired snapshots"""
        async def cleanup():
            while self.running:
                await asyncio.sleep(60)  # Run every minute
                await self._cleanup_expired_snapshots()
        
        self.background_tasks['cleanup'] = asyncio.create_task(cleanup())
    
    async def _cleanup_expired_snapshots(self):
        """Clean up expired snapshots"""
        now = datetime.now()
        expired_keys = []
        
        for attacker_id, snapshot in self.snapshots.items():
            snapshot_time = datetime.fromisoformat(snapshot['timestamp'])
            age = (now - snapshot_time).total_seconds()
            
            if age > self.config.SNAPSHOT_TTL:
                expired_keys.append(attacker_id)
        
        for key in expired_keys:
            del self.snapshots[key]
            logger.debug(f"Cleaned up expired snapshot for {key}")
    
    async def create_snapshot(self, attacker_id: str, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a frozen snapshot of attacker state
        """
        snapshot = {
            'snapshot_id': f"{attacker_id}_{int(datetime.now().timestamp())}",
            'attacker_id': attacker_id,
            'timestamp': datetime.now().isoformat(),
            'profile': profile_data.copy(),
            'frozen_at': datetime.now().isoformat(),
            'expires_at': (datetime.now() + timedelta(seconds=self.config.SNAPSHOT_TTL)).isoformat(),
            'state': 'frozen'
        }
        
        self.snapshots[attacker_id] = snapshot
        self.system_metrics['total_snapshots'] += 1
        
        logger.info(f"Created snapshot {snapshot['snapshot_id']} for attacker {attacker_id}")
        return snapshot
    
    async def process_attacker(self, attacker_id: str, profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process attacker through temporal delay
        Returns temporal status including delay information
        """
        if not self.running:
            return {'status': 'not_running'}
        
        # Check if attacker is frozen
        is_frozen = self.frozen_attackers.get(attacker_id, False)
        
        # Create or update snapshot
        if attacker_id not in self.snapshots:
            snapshot = self.create_snapshot(attacker_id, profile)
        else:
            snapshot = self.snapshots[attacker_id]
            snapshot['profile'] = profile.copy()
            snapshot['timestamp'] = datetime.now().isoformat()
        
        # Initialize request queue if needed
        if attacker_id not in self.request_queue:
            self.request_queue[attacker_id] = deque(maxlen=self.config.MAX_REQUEST_QUEUE_SIZE)
        
        # Calculate delay status
        snapshot_time = datetime.fromisoformat(snapshot['frozen_at'])
        elapsed = (datetime.now() - snapshot_time).total_seconds()
        remaining = max(0, self.config.TEMPORAL_DELAY_SECONDS - elapsed)
        progress = min(1.0, elapsed / self.config.TEMPORAL_DELAY_SECONDS)
        
        status = {
            'attacker_id': attacker_id,
            'snapshot_id': snapshot['snapshot_id'],
            'is_frozen': is_frozen,
            'delay_seconds': self.config.TEMPORAL_DELAY_SECONDS,
            'elapsed_seconds': elapsed,
            'remaining_seconds': remaining,
            'progress': progress,
            'status': 'delayed' if remaining > 0 else 'released',
            'timestamp': datetime.now().isoformat()
        }
        
        # Generate alert if delay is near completion
        if remaining < 60 and remaining > 55:  # Alert when 1 minute remaining
            alert = {
                'level': 'WARNING',
                'message': f'Attacker {attacker_id} will be released in {int(remaining)} seconds',
                'attacker_id': attacker_id,
                'timestamp': datetime.now().isoformat(),
                'type': 'temporal_release_imminent'
            }
            status['alert'] = alert
            self.system_metrics['alerts_generated'] += 1
        
        # Generate critical alert if delay is complete
        if remaining == 0 and not is_frozen:
            alert = {
                'level': 'CRITICAL',
                'message': f'Attacker {attacker_id} temporal delay complete, action imminent',
                'attacker_id': attacker_id,
                'timestamp': datetime.now().isoformat(),
                'type': 'temporal_release_complete'
            }
            status['alert'] = alert
            self.system_metrics['alerts_generated'] += 1
        
        self.system_metrics['active_delays'] = len(self.snapshots)
        
        return status
    
    async def freeze_attacker(self, attacker_id: str) -> Dict[str, Any]:
        """
        Freeze an attacker (stop temporal countdown)
        """
        if attacker_id not in self.snapshots:
            return {'error': 'No snapshot found for attacker'}
        
        self.frozen_attackers[attacker_id] = True
        snapshot = self.snapshots[attacker_id]
        snapshot['state'] = 'frozen_by_admin'
        
        logger.info(f"Frozen attacker {attacker_id}")
        
        return {
            'attacker_id': attacker_id,
            'status': 'frozen',
            'snapshot_id': snapshot['snapshot_id'],
            'timestamp': datetime.now().isoformat()
        }
    
    async def unfreeze_attacker(self, attacker_id: str) -> Dict[str, Any]:
        """
        Unfreeze an attacker (resume temporal countdown)
        """
        if attacker_id not in self.frozen_attackers:
            return {'error': 'Attacker not frozen'}
        
        del self.frozen_attackers[attacker_id]
        snapshot = self.snapshots.get(attacker_id, {})
        snapshot['state'] = 'active'
        
        logger.info(f"Unfrozen attacker {attacker_id}")
        
        return {
            'attacker_id': attacker_id,
            'status': 'active',
            'snapshot_id': snapshot.get('snapshot_id'),
            'timestamp': datetime.now().isoformat()
        }
    
    async def serve_snapshot_response(self, attacker_id: str) -> Optional[Dict[str, Any]]:
        """
        Serve a frozen snapshot response to attacker
        """
        if attacker_id not in self.snapshots:
            return None
        
        snapshot = self.snapshots[attacker_id]
        
        # Check if snapshot is expired
        snapshot_time = datetime.fromisoformat(snapshot['frozen_at'])
        elapsed = (datetime.now() - snapshot_time).total_seconds()
        
        if elapsed < self.config.TEMPORAL_DELAY_SECONDS:
            # Serve frozen response
            return {
                'type': 'snapshot',
                'data': snapshot['profile'],
                'is_frozen': True,
                'delay_remaining': self.config.TEMPORAL_DELAY_SECONDS - elapsed
            }
        else:
            # Serve real response
            return {
                'type': 'real',
                'is_frozen': False,
                'delay_remaining': 0
            }
    
    async def analyze_in_background(self, attacker_id: str, snapshot: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze attacker in background while delay is active
        """
        # Simulate background analysis
        await asyncio.sleep(random.uniform(1, 3))
        
        analysis = {
            'attacker_id': attacker_id,
            'analysis_type': 'background',
            'threat_level': self._calculate_threat_level(snapshot['profile']),
            'predicted_actions': self._predict_actions(snapshot['profile']),
            'recommendations': self._generate_recommendations(snapshot['profile']),
            'timestamp': datetime.now().isoformat()
        }
        
        return analysis
    
    def _calculate_threat_level(self, profile: Dict[str, Any]) -> str:
        """Calculate threat level from profile"""
        knowledge = profile.get('knowledge_level', 0)
        speed = profile.get('speed_score', 0)
        persistence = profile.get('persistence_score', 0)
        
        combined = (knowledge * 0.4) + (speed * 0.3) + (persistence * 0.3)
        
        if combined >= self.config.THREAT_LEVEL_CRITICAL:
            return 'CRITICAL'
        elif combined >= self.config.THREAT_LEVEL_HIGH:
            return 'HIGH'
        elif combined >= self.config.THREAT_LEVEL_MEDIUM:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def _predict_actions(self, profile: Dict[str, Any]) -> List[str]:
        """Predict next actions based on profile"""
        classification = profile.get('classification', 'UNKNOWN')
        
        predictions = {
            'SCRIPT_KIDDIE': ['random_port_scan', 'vulnerability_exploit'],
            'APT_AGENT': ['lateral_movement', 'persistence', 'exfiltration'],
            'INSIDER_THREAT': ['data_access', 'privilege_escalation'],
            'AI_POWERED_BOT': ['automated_exploit', 'c2_communication'],
            'UNKNOWN': ['reconnaissance', 'probe']
        }
        
        return predictions.get(classification, predictions['UNKNOWN'])
    
    def _generate_recommendations(self, profile: Dict[str, Any]) -> List[str]:
        """Generate defense recommendations"""
        classification = profile.get('classification', 'UNKNOWN')
        
        recommendations = {
            'SCRIPT_KIDDIE': ['Block IP', 'Log activity', 'No escalation'],
            'APT_AGENT': ['Deep inspection', 'Network segmentation', 'Full logging'],
            'INSIDER_THREAT': ['Access review', 'UEBA monitoring', 'DLP alerts'],
            'AI_POWERED_BOT': ['Rate limiting', 'CAPTCHA', 'Adversarial poisoning'],
            'UNKNOWN': ['Monitor', 'Analyze patterns', 'Update signatures']
        }
        
        return recommendations.get(classification, recommendations['UNKNOWN'])
    
    def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        return self.system_metrics
    
    def get_snapshot(self, attacker_id: str) -> Optional[Dict[str, Any]]:
        """Get snapshot for specific attacker"""
        return self.snapshots.get(attacker_id)
    
    def get_all_snapshots(self) -> Dict[str, Dict[str, Any]]:
        """Get all snapshots"""
        return self.snapshots
    
    def reset_attacker(self, attacker_id: str):
        """Reset attacker data"""
        if attacker_id in self.snapshots:
            del self.snapshots[attacker_id]
        if attacker_id in self.request_queue:
            del self.request_queue[attacker_id]
        if attacker_id in self.delayed_requests:
            del self.delayed_requests[attacker_id]
        if attacker_id in self.frozen_attackers:
            del self.frozen_attackers[attacker_id]

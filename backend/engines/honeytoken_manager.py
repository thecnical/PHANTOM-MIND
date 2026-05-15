"""
PHANTOM MIND v3.0 - Honeytoken Manager
Tracks all honeytokens across the system
"""

import asyncio
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from loguru import logger

from config import Config


class Honeytoken(BaseModel):
    """Honeytoken base model"""
    token_id: str = Field(description="Unique token ID (UUID4)")
    token_type: str = Field(description="Type of honeytoken (credential, document, database, etc.)")
    status: str = Field(description="Status: planted/accessed/triggered")
    created_at: str = Field(description="Creation timestamp")
    planted_at: Optional[str] = Field(None, description="When token was planted")
    accessed_at: Optional[str] = Field(None, description="When token was first accessed")
    triggered_at: Optional[str] = Field(None, description="When token was triggered")
    attacker_id: Optional[str] = Field(None, description="Attacker who accessed token")
    location: str = Field(description="Where token is planted")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class HoneytokenManager:
    """
    Central manager for all honeytokens in the system
    Tracks creation, access, and triggering of honeytokens
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.honeytokens: Dict[str, Honeytoken] = {}
        self.access_log: List[Dict[str, Any]] = []
        self.alerts_generated = 0
        self.system_metrics = {
            'total_honeytokens': 0,
            'planted': 0,
            'accessed': 0,
            'triggered': 0,
            'alerts_generated': 0
        }
        
    async def start(self):
        """Initialize the honeytoken manager"""
        logger.info("Starting Honeytoken Manager")
        self.running = True
        logger.info("Honeytoken Manager started")
    
    async def stop(self):
        """Stop the honeytoken manager"""
        logger.info("Stopping Honeytoken Manager")
        self.running = False
        logger.info("Honeytoken Manager stopped")
    
    def create_honeytoken(self, token_type: str, location: str, 
                         metadata: Optional[Dict[str, Any]] = None) -> Honeytoken:
        """
        Create a new honeytoken
        """
        token = Honeytoken(
            token_id=str(uuid.uuid4()),
            token_type=token_type,
            status="planted",
            created_at=datetime.now().isoformat(),
            planted_at=datetime.now().isoformat(),
            location=location,
            metadata=metadata or {}
        )
        
        self.honeytokens[token.token_id] = token
        self.system_metrics['total_honeytokens'] += 1
        self.system_metrics['planted'] += 1
        
        logger.info(f"Created honeytoken {token.token_id} of type {token_type} at {location}")
        
        return token
    
    def mark_accessed(self, token_id: str, attacker_id: str, 
                     source_ip: str, user_agent: str) -> Optional[Honeytoken]:
        """
        Mark honeytoken as accessed
        """
        if token_id not in self.honeytokens:
            logger.warning(f"Honeytoken {token_id} not found")
            return None
        
        token = self.honeytokens[token_id]
        
        if token.status == "planted":
            token.status = "accessed"
            token.accessed_at = datetime.now().isoformat()
            token.attacker_id = attacker_id
            token.metadata['source_ip'] = source_ip
            token.metadata['user_agent'] = user_agent
            
            self.system_metrics['accessed'] += 1
            
            # Log access
            self.access_log.append({
                'token_id': token_id,
                'timestamp': datetime.now().isoformat(),
                'attacker_id': attacker_id,
                'source_ip': source_ip,
                'user_agent': user_agent,
                'event_type': 'access'
            })
            
            logger.info(f"Honeytoken {token_id} accessed by {attacker_id} from {source_ip}")
        
        return token
    
    def mark_triggered(self, token_id: str, action_taken: str) -> Optional[Honeytoken]:
        """
        Mark honeytoken as triggered (full compromise detected)
        """
        if token_id not in self.honeytokens:
            logger.warning(f"Honeytoken {token_id} not found")
            return None
        
        token = self.honeytokens[token_id]
        
        if token.status in ["planted", "accessed"]:
            token.status = "triggered"
            token.triggered_at = datetime.now().isoformat()
            token.metadata['action_taken'] = action_taken
            
            self.system_metrics['triggered'] += 1
            self.system_metrics['alerts_generated'] += 1
            
            # Log trigger
            self.access_log.append({
                'token_id': token_id,
                'timestamp': datetime.now().isoformat(),
                'attacker_id': token.attacker_id,
                'action_taken': action_taken,
                'event_type': 'trigger'
            })
            
            logger.warning(f"Honeytoken {token_id} TRIGGERED - {action_taken}")
        
        return token
    
    def get_honeytoken(self, token_id: str) -> Optional[Honeytoken]:
        """Get honeytoken by ID"""
        return self.honeytokens.get(token_id)
    
    def get_honeytokens_by_status(self, status: str) -> List[Honeytoken]:
        """Get all honeytokens with specific status"""
        return [token for token in self.honeytokens.values() if token.status == status]
    
    def get_honeytokens_by_type(self, token_type: str) -> List[Honeytoken]:
        """Get all honeytokens of specific type"""
        return [token for token in self.honeytokens.values() if token.token_type == token_type]
    
    def get_honeytokens_by_attacker(self, attacker_id: str) -> List[Honeytoken]:
        """Get all honeytokens accessed by specific attacker"""
        return [token for token in self.honeytokens.values() 
                if token.attacker_id == attacker_id and token.status != "planted"]
    
    def get_all_honeytokens(self) -> List[Honeytoken]:
        """Get all honeytokens"""
        return list(self.honeytokens.values())
    
    def get_access_log(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent access log entries"""
        return self.access_log[-limit:] if self.access_log else []
    
    def get_access_log_by_attacker(self, attacker_id: str) -> List[Dict[str, Any]]:
        """Get access log entries for specific attacker"""
        return [log for log in self.access_log if log.get('attacker_id') == attacker_id]
    
    def delete_honeytoken(self, token_id: str) -> bool:
        """Delete a honeytoken"""
        if token_id in self.honeytokens:
            del self.honeytokens[token_id]
            logger.info(f"Deleted honeytoken {token_id}")
            return True
        return False
    
    def cleanup_expired(self, ttl_hours: int = 168) -> int:
        """
        Cleanup honeytokens older than TTL (default 7 days)
        Returns number of tokens cleaned up
        """
        cutoff = datetime.now() - timedelta(hours=ttl_hours)
        cleaned = 0
        
        tokens_to_delete = []
        for token_id, token in self.honeytokens.items():
            created = datetime.fromisoformat(token.created_at)
            if created < cutoff and token.status == "planted":
                tokens_to_delete.append(token_id)
        
        for token_id in tokens_to_delete:
            self.delete_honeytoken(token_id)
            cleaned += 1
        
        if cleaned > 0:
            logger.info(f"Cleaned up {cleaned} expired honeytokens")
        
        return cleaned
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        return self.system_metrics.copy()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get detailed statistics"""
        total = len(self.honeytokens)
        if total == 0:
            return {'total': 0, 'by_status': {}, 'by_type': {}}
        
        by_status = {}
        for token in self.honeytokens.values():
            by_status[token.status] = by_status.get(token.status, 0) + 1
        
        by_type = {}
        for token in self.honeytokens.values():
            by_type[token.token_type] = by_type.get(token.token_type, 0) + 1
        
        return {
            'total': total,
            'by_status': by_status,
            'by_type': by_type,
            'recent_accesses': len([log for log in self.access_log 
                                   if (datetime.now() - datetime.fromisoformat(log['timestamp'])).total_seconds() < 3600])
        }


from datetime import timedelta

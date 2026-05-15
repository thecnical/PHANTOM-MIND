"""
PHANTOM MIND v2.0 - Redis Client
Redis client for caching and session management
"""

import logging
import json
from typing import Optional, Any
import redis.asyncio as redis
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RedisClient:
    """Redis client for caching and session management"""
    
    def __init__(self, config: Config):
        self.config = config
        self.client: Optional[redis.Redis] = None
    
    async def connect(self):
        """Connect to Redis"""
        try:
            self.client = redis.from_url(
                self.config.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
                max_connections=self.config.REDIS_MAX_CONNECTIONS
            )
            
            # Test connection
            await self.client.ping()
            logger.info("Connected to Redis")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from Redis"""
        if self.client:
            await self.client.close()
            logger.info("Disconnected from Redis")
    
    async def get(self, key: str) -> Optional[str]:
        """Get value from Redis"""
        if not self.client:
            return None
        return await self.client.get(key)
    
    async def set(self, key: str, value: str, ttl: Optional[int] = None):
        """Set value in Redis"""
        if not self.client:
            return
        if ttl:
            await self.client.setex(key, ttl, value)
        else:
            await self.client.set(key, value)
    
    async def delete(self, key: str):
        """Delete key from Redis"""
        if not self.client:
            return
        await self.client.delete(key)
    
    async def get_json(self, key: str) -> Optional[Any]:
        """Get JSON value from Redis"""
        value = await self.get(key)
        if value:
            return json.loads(value)
        return None
    
    async def set_json(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set JSON value in Redis"""
        await self.set(key, json.dumps(value), ttl)
    
    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        if not self.client:
            return False
        return await self.client.exists(key) > 0

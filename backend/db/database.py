"""
PHANTOM MIND v2.0 - Database Connection
PostgreSQL database connection using SQLAlchemy async
"""

import logging
from typing import Optional
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base = declarative_base()


class Database:
    """PostgreSQL database connection manager"""
    
    def __init__(self, config: Config):
        self.config = config
        self.engine = None
        self.async_session = None
    
    async def connect(self):
        """Connect to PostgreSQL database"""
        try:
            self.engine = create_async_engine(
                self.config.POSTGRES_URL,
                pool_size=self.config.POSTGRES_POOL_SIZE,
                echo=self.config.DEBUG_MODE
            )
            
            self.async_session = async_sessionmaker(
                self.engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
            
            logger.info("Connected to PostgreSQL database")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from database"""
        if self.engine:
            await self.engine.dispose()
            logger.info("Disconnected from PostgreSQL database")
    
    async def get_session(self) -> AsyncSession:
        """Get database session"""
        return self.async_session()
    
    async def create_tables(self):
        """Create all tables"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created")

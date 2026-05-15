"""
PHANTOM MIND v4.0 - Central Configuration
All environment variables with defaults, layer enable/disable toggles,
threat level thresholds, Claude API settings, and connection strings.
"""

import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Central configuration for PHANTOM MIND system"""
    
    # ==================== API Configuration ====================
    API_HOST: str = os.getenv('API_HOST', '0.0.0.0')
    API_PORT: int = int(os.getenv('API_PORT', '8000'))
    
    # ==================== Grok AI API Settings (xAI) ====================
    GROK_API_KEY: Optional[str] = os.getenv('GROK_API_KEY')
    GROK_MODEL: str = os.getenv('GROK_MODEL', 'grok-3')
    GROK_MAX_TOKENS: int = int(os.getenv('GROK_MAX_TOKENS', '4096'))
    GROK_TEMPERATURE: float = float(os.getenv('GROK_TEMPERATURE', '0.7'))
    GROK_BASE_URL: str = os.getenv('GROK_BASE_URL', 'https://api.x.ai/v1')
    
    # ==================== Redis Configuration ====================
    REDIS_HOST: str = os.getenv('REDIS_HOST', 'localhost')
    REDIS_PORT: int = int(os.getenv('REDIS_PORT', '6379'))
    REDIS_DB: int = int(os.getenv('REDIS_DB', '0'))
    REDIS_PASSWORD: Optional[str] = os.getenv('REDIS_PASSWORD')
    REDIS_URL: str = os.getenv('REDIS_URL', f'redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}')
    REDIS_MAX_CONNECTIONS: int = int(os.getenv('REDIS_MAX_CONNECTIONS', '50'))
    
    # ==================== PostgreSQL Configuration ====================
    POSTGRES_HOST: str = os.getenv('POSTGRES_HOST', 'localhost')
    POSTGRES_PORT: int = int(os.getenv('POSTGRES_PORT', '5432'))
    POSTGRES_USER: str = os.getenv('POSTGRES_USER', 'phantom_user')
    POSTGRES_PASSWORD: str = os.getenv('POSTGRES_PASSWORD', 'phantom_password')
    POSTGRES_DB: str = os.getenv('POSTGRES_DB', 'phantom_mind')
    POSTGRES_URL: str = os.getenv('POSTGRES_URL', 
        f'postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}')
    POSTGRES_POOL_SIZE: int = int(os.getenv('POSTGRES_POOL_SIZE', '20'))
    
    # ==================== Temporal Engine Configuration ====================
    TEMPORAL_DELAY_SECONDS: int = int(os.getenv('TEMPORAL_DELAY_SECONDS', '480'))
    SNAPSHOT_TTL: int = int(os.getenv('SNAPSHOT_TTL', '600'))
    REQUEST_QUEUE_TTL: int = int(os.getenv('REQUEST_QUEUE_TTL', '3600'))
    MAX_CONCURRENT_ATTACKERS: int = int(os.getenv('MAX_CONCURRENT_ATTACKERS', '100'))
    
    # ==================== Layer Enable/Disable Toggles ====================
    ENABLE_SCHRODINGER: bool = os.getenv('ENABLE_SCHRODINGER', 'true').lower() == 'true'
    ENABLE_PSYCHOGRAPHIC: bool = os.getenv('ENABLE_PSYCHOGRAPHIC', 'true').lower() == 'true'
    ENABLE_TEMPORAL: bool = os.getenv('ENABLE_TEMPORAL', 'true').lower() == 'true'
    ENABLE_PREDICTIVE: bool = os.getenv('ENABLE_PREDICTIVE', 'true').lower() == 'true'
    ENABLE_AI_VS_AI: bool = os.getenv('ENABLE_AI_VS_AI', 'true').lower() == 'true'
    ENABLE_BRAIN: bool = os.getenv('ENABLE_BRAIN', 'true').lower() == 'true'
    
    # ==================== Threat Level Thresholds ====================
    THREAT_LEVEL_CRITICAL: int = int(os.getenv('THREAT_LEVEL_CRITICAL', '80'))
    THREAT_LEVEL_HIGH: int = int(os.getenv('THREAT_LEVEL_HIGH', '60'))
    THREAT_LEVEL_MEDIUM: int = int(os.getenv('THREAT_LEVEL_MEDIUM', '40'))
    THREAT_LEVEL_LOW: int = int(os.getenv('THREAT_LEVEL_LOW', '20'))
    
    # ==================== Processing Intervals ====================
    NETWORK_PROCESSING_INTERVAL: float = float(os.getenv('NETWORK_PROCESSING_INTERVAL', '0.1'))
    PROFILING_INTERVAL: float = float(os.getenv('PROFILING_INTERVAL', '1.0'))
    TEMPORAL_PROCESSING_INTERVAL: float = float(os.getenv('TEMPORAL_PROCESSING_INTERVAL', '0.5'))
    PREDICTION_INTERVAL: float = float(os.getenv('PREDICTION_INTERVAL', '2.0'))
    AI_BATTLE_INTERVAL: float = float(os.getenv('AI_BATTLE_INTERVAL', '5.0'))
    BRAIN_ANALYSIS_INTERVAL: float = float(os.getenv('BRAIN_ANALYSIS_INTERVAL', '10.0'))
    
    # ==================== Alert Configuration ====================
    ALERT_ESCALATION_TIMEOUT: int = int(os.getenv('ALERT_ESCALATION_TIMEOUT', '120'))
    MAX_ALERTS_PER_ATTACKER: int = int(os.getenv('MAX_ALERTS_PER_ATTACKER', '50'))
    ALERT_RETENTION_HOURS: int = int(os.getenv('ALERT_RETENTION_HOURS', '24'))
    
    # ==================== Logging Configuration ====================
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE: str = os.getenv('LOG_FILE', 'logs/phantom_mind.log')
    LOG_FORMAT: str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # ==================== System Mode ====================
    PHANTOM_MODE: str = os.getenv('PHANTOM_MODE', 'active')  # active, passive, simulation
    DEBUG_MODE: bool = os.getenv('DEBUG_MODE', 'false').lower() == 'true'
    
    # ==================== WebSocket Configuration ====================
    WS_HOST: str = os.getenv('WS_HOST', '0.0.0.0')
    WS_PORT: int = int(os.getenv('WS_PORT', '8000'))
    WS_PATH: str = os.getenv('WS_PATH', '/ws/dashboard')
    
    # ==================== Psychographic Profiler Settings ====================
    CLASSIFICATION_CONFIDENCE_THRESHOLD: float = float(os.getenv('CLASSIFICATION_CONFIDENCE_THRESHOLD', '0.7'))
    KNOWLEDGE_LEVEL_THRESHOLD: int = int(os.getenv('KNOWLEDGE_LEVEL_THRESHOLD', '50'))
    PERSISTENCE_THRESHOLD: float = float(os.getenv('PERSISTENCE_THRESHOLD', '0.6'))
    BURST_DETECTION_WINDOW: int = int(os.getenv('BURST_DETECTION_WINDOW', '10'))
    BURST_THRESHOLD: int = int(os.getenv('BURST_THRESHOLD', '5'))
    
    # ==================== Predictive Strike Settings ====================
    PREDICTION_HORIZON_MINUTES: int = int(os.getenv('PREDICTION_HORIZON_MINUTES', '30'))
    MIN_PREDICTION_CONFIDENCE: float = float(os.getenv('MIN_PREDICTION_CONFIDENCE', '0.5'))
    TOP_N_PREDICTIONS: int = int(os.getenv('TOP_N_PREDICTIONS', '5'))
    HONEYTOKEN_COUNT: int = int(os.getenv('HONEYTOKEN_COUNT', '10'))
    
    # ==================== AI vs AI Settings ====================
    AI_BATTLE_ROUNDS: int = int(os.getenv('AI_BATTLE_ROUNDS', '3'))
    POISON_INJECTION_RATE: float = float(os.getenv('POISON_INJECTION_RATE', '0.1'))
    ADVERSARIAL_TRAINING_ENABLED: bool = os.getenv('ADVERSARIAL_TRAINING_ENABLED', 'true').lower() == 'true'
    DEFENSE_ADAPTATION_RATE: float = float(os.getenv('DEFENSE_ADAPTATION_RATE', '0.05'))
    
    # ==================== Schrodinger Network Settings ====================
    FAKE_NETWORK_ENABLED: bool = os.getenv('FAKE_NETWORK_ENABLED', 'true').lower() == 'true'
    FAKE_PORTS: list = [22, 80, 443, 3389, 8080]
    FAKE_SERVICES: dict = {
        22: 'SSH',
        80: 'HTTP',
        443: 'HTTPS',
        3389: 'RDP',
        8080: 'HTTP-Alt'
    }
    
    # ==================== Database Configuration ====================
    DATABASE_PATH: str = os.getenv('DATABASE_PATH', 'data/phantom_mind.db')
    DATABASE_POOL_SIZE: int = int(os.getenv('DATABASE_POOL_SIZE', '10'))
    
    # ==================== Performance Settings ====================
    MAX_REQUEST_QUEUE_SIZE: int = int(os.getenv('MAX_REQUEST_QUEUE_SIZE', '1000'))
    MAX_TIMELINE_SIZE: int = int(os.getenv('MAX_TIMELINE_SIZE', '1000'))
    CACHE_TTL_SECONDS: int = int(os.getenv('CACHE_TTL_SECONDS', '300'))
    
    # ==================== Security Settings ====================
    ENCRYPTION_KEY: Optional[str] = os.getenv('ENCRYPTION_KEY')
    API_RATE_LIMIT: int = int(os.getenv('API_RATE_LIMIT', '100'))
    WS_RATE_LIMIT: int = int(os.getenv('WS_RATE_LIMIT', '50'))
    
    # ==================== JWT Authentication ====================
    JWT_SECRET_KEY: str = os.getenv('JWT_SECRET_KEY', 'change-me-immediately')
    JWT_ALGORITHM: str = os.getenv('JWT_ALGORITHM', 'HS256')
    JWT_EXPIRE_MINUTES: int = int(os.getenv('JWT_EXPIRE_MINUTES', '60'))
    
    # ==================== SIEM Configuration ====================
    SIEM_ENABLED: str = os.getenv('SIEM_ENABLED', 'none')  # none, splunk, elk, both
    SPLUNK_HEC_URL: str = os.getenv('SPLUNK_HEC_URL', 'https://localhost:8088')
    SPLUNK_HEC_TOKEN: Optional[str] = os.getenv('SPLUNK_HEC_TOKEN')
    SPLUNK_INDEX: str = os.getenv('SPLUNK_INDEX', 'phantom_mind')
    ELK_URL: str = os.getenv('ELK_URL', 'https://localhost:9200')
    ELK_USERNAME: Optional[str] = os.getenv('ELK_USERNAME')
    ELK_PASSWORD: Optional[str] = os.getenv('ELK_PASSWORD')
    ELK_INDEX_PREFIX: str = os.getenv('ELK_INDEX_PREFIX', 'phantom-mind')
    
    # ==================== Admin Configuration ====================
    ADMIN_EMAIL: str = os.getenv('ADMIN_EMAIL', 'admin@phantommind.io')
    ADMIN_PASSWORD: str = os.getenv('ADMIN_PASSWORD', 'change-me-immediately')
    
    # ==================== v5.0 Configuration ====================
    # Threat Intelligence
    NVD_API_KEY: str = os.getenv('NVD_API_KEY', '')
    CISA_KEV_URL: str = os.getenv('CISA_KEV_URL', 'https://www.cisa.gov/known-exploited-vulnerabilities-catalog.json')
    
    # Autonomous Defense
    ENABLE_AUTONOMOUS_DEFENSE: bool = os.getenv('ENABLE_AUTONOMOUS_DEFENSE', 'true').lower() == 'true'
    AUTONOMOUS_DEFENSE_COOLDOWN: int = int(os.getenv('AUTONOMOUS_DEFENSE_COOLDOWN', '300'))
    DEFENSE_SAFETY_MODE: bool = os.getenv('DEFENSE_SAFETY_MODE', 'true').lower() == 'true'
    
    # AI Assistant
    ENABLE_AI_ASSISTANT: bool = os.getenv('ENABLE_AI_ASSISTANT', 'true').lower() == 'true'
    AI_ASSISTANT_MODEL: str = os.getenv('AI_ASSISTANT_MODEL', 'grok-3')
    
    # Compliance Engine
    ENABLE_COMPLIANCE_ENGINE: bool = os.getenv('ENABLE_COMPLIANCE_ENGINE', 'true').lower() == 'true'
    COMPLIANCE_FRAMEWORKS: str = os.getenv('COMPLIANCE_FRAMEWORKS', 'soc2,iso27001,nist_csf,pci_dss')
    
    # ==================== v6.0 Version Info ====================
    VERSION: str = "6.0.0"
    EDITION: str = "Enterprise Autonomous Intelligence - Grok AI Powered"
    
    @classmethod
    def validate(cls) -> bool:
        """Validate configuration"""
        errors = []
        
        # JWT secret security check
        if cls.JWT_SECRET_KEY in ['change-me-immediately', 'phantom-secret-key', 'secret', '']:
            errors.append("JWT_SECRET_KEY must be changed from default value")
        
        if len(cls.JWT_SECRET_KEY) < 32:
            errors.append("JWT_SECRET_KEY must be at least 32 characters")
        
        # Admin credentials security check
        if cls.ADMIN_PASSWORD in ['change-me-immediately', 'admin', 'password', '']:
            errors.append("ADMIN_PASSWORD must be changed from default value")
        
        if cls.GROK_API_KEY and cls.ENABLE_BRAIN:
            if not cls.GROK_API_KEY.startswith('gsk_'):
                errors.append("Invalid Grok API key format (must start with 'gsk_')")
            if len(cls.GROK_API_KEY) < 20:
                errors.append("Invalid Grok API key format (too short)")
        
        if cls.MAX_CONCURRENT_ATTACKERS < 1:
            errors.append("MAX_CONCURRENT_ATTACKERS must be at least 1")
        
        if cls.TEMPORAL_DELAY_SECONDS < 60:
            errors.append("TEMPORAL_DELAY_SECONDS must be at least 60 seconds")
        
        if errors:
            for error in errors:
                print(f"Configuration Error: {error}")
            return False
        
        return True
    
    @classmethod
    def get_config_dict(cls) -> dict:
        """Get configuration as dictionary"""
        return {
            'api': {
                'host': cls.API_HOST,
                'port': cls.API_PORT
            },
            'grok_ai': {
                'api_key': cls.GROK_API_KEY,
                'model': cls.GROK_MODEL,
                'max_tokens': cls.GROK_MAX_TOKENS,
                'temperature': cls.GROK_TEMPERATURE,
                'base_url': cls.GROK_BASE_URL
            },
            'redis': {
                'url': cls.REDIS_URL,
                'max_connections': cls.REDIS_MAX_CONNECTIONS
            },
            'postgres': {
                'url': cls.POSTGRES_URL,
                'pool_size': cls.POSTGRES_POOL_SIZE
            },
            'temporal': {
                'delay_seconds': cls.TEMPORAL_DELAY_SECONDS,
                'snapshot_ttl': cls.SNAPSHOT_TTL,
                'max_concurrent_attackers': cls.MAX_CONCURRENT_ATTACKERS
            },
            'layers': {
                'schrodinger': cls.ENABLE_SCHRODINGER,
                'psychographic': cls.ENABLE_PSYCHOGRAPHIC,
                'temporal': cls.ENABLE_TEMPORAL,
                'predictive': cls.ENABLE_PREDICTIVE,
                'ai_vs_ai': cls.ENABLE_AI_VS_AI,
                'brain': cls.ENABLE_BRAIN,
                'mitre_mapper': True,
                'siem_integration': True,
                'tenant_manager': True,
                'report_generator': True
            },
            'threat_levels': {
                'critical': cls.THREAT_LEVEL_CRITICAL,
                'high': cls.THREAT_LEVEL_HIGH,
                'medium': cls.THREAT_LEVEL_MEDIUM,
                'low': cls.THREAT_LEVEL_LOW
            },
            'intervals': {
                'network': cls.NETWORK_PROCESSING_INTERVAL,
                'profiling': cls.PROFILING_INTERVAL,
                'temporal': cls.TEMPORAL_PROCESSING_INTERVAL,
                'prediction': cls.PREDICTION_INTERVAL,
                'ai_battle': cls.AI_BATTLE_INTERVAL,
                'brain': cls.BRAIN_ANALYSIS_INTERVAL
            },
            'alerts': {
                'escalation_timeout': cls.ALERT_ESCALATION_TIMEOUT,
                'max_per_attacker': cls.MAX_ALERTS_PER_ATTACKER,
                'retention_hours': cls.ALERT_RETENTION_HOURS
            },
            'logging': {
                'level': cls.LOG_LEVEL,
                'file': cls.LOG_FILE,
                'format': cls.LOG_FORMAT
            },
            'mode': {
                'phantom': cls.PHANTOM_MODE,
                'debug': cls.DEBUG_MODE
            }
        }

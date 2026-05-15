"""
PHANTOM MIND v4.0 - Data Models
"""

from .attacker import Attacker, AttackerProfile
from .alert import Alert
from .snapshot import Snapshot
from .prediction import Prediction
# from .session import Session, Decision, DecisionChain, DecisionChainNode, DecisionChainUpdate  # TODO: Create session.py
from .ioc import Indicator, IOCBundle
from .honeytoken import Honeytoken
from .replay import ReplayEvent, ReplaySession
from .mitre import (
    MitreTechnique, TacticChain, Mitigation, CoverageReport,
    AttackNavigatorLayer, AttackerAction
)
from .siem_event import (
    SecurityEvent, SplunkEvent, ELKDocument, ConnectionStatus, SIEMConfig
)
from .tenant import (
    Tenant, TenantStats, UserLogin, UserRegister, TokenResponse, JWTPayload
)
from .report import (
    Finding, RiskRating, TechnicalReport, RemediationPlan, ExecutiveSummary
)
from .intel import (
    CVE, ThreatActor, CISAKEV, IntelFeed, IntelSearchRequest, IntelCorrelation
)
from .autonomous import (
    DefenseRule, DefenseAction, DefenseWhitelist, DefenseStats,
    DefenseRequest, DefenseActionType, DefenseStatus
)
from .assistant import (
    ChatMessage, ChatSession, AssistantType, AssistantRequest, AssistantResponse,
    AttackPlan, DefenseRecommendation, ComplianceGap, AssistantStats
)
from .compliance import (
    ComplianceControl, ComplianceReport, DailyBriefing, ComplianceAuditLog,
    ComplianceFramework, ControlStatus, ComplianceStats
)

__all__ = [
    # v2.0 Models
    # 'Session', 'Decision', 'DecisionChain', 'DecisionChainNode', 'DecisionChainUpdate',  # TODO: Create session.py
    'Attacker', 'AttackerProfile',
    'Indicator', 'IOCBundle', 'Honeytoken', 'ReplayEvent', 'ReplaySession',
    # v4.0 Models
    'MitreTechnique', 'TacticChain', 'Mitigation', 'CoverageReport',
    'AttackNavigatorLayer', 'AttackerAction',
    'SecurityEvent', 'SplunkEvent', 'ELKDocument', 'ConnectionStatus', 'SIEMConfig',
    'Tenant', 'TenantStats', 'UserLogin', 'UserRegister', 'TokenResponse', 'JWTPayload',
    'Finding', 'RiskRating', 'TechnicalReport', 'RemediationPlan', 'ExecutiveSummary',
    # v5.0 Models
    'CVE', 'ThreatActor', 'CISAKEV', 'IntelFeed', 'IntelSearchRequest', 'IntelCorrelation',
    'DefenseRule', 'DefenseAction', 'DefenseWhitelist', 'DefenseStats',
    'DefenseRequest', 'DefenseActionType', 'DefenseStatus',
    'ChatMessage', 'ChatSession', 'AssistantType', 'AssistantRequest', 'AssistantResponse',
    'AttackPlan', 'DefenseRecommendation', 'ComplianceGap', 'AssistantStats',
    'ComplianceControl', 'ComplianceReport', 'DailyBriefing', 'ComplianceAuditLog',
    'ComplianceFramework', 'ControlStatus', 'ComplianceStats',
    'Alert', 'Snapshot', 'Prediction'
]

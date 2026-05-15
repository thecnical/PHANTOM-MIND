"""
PHANTOM MIND v4.0 - SQLAlchemy ORM Models
Database persistence layer for multi-tenant data
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime,
    Text, JSON, ForeignKey, Index, BigInteger
)
from sqlalchemy.orm import relationship
from db.database import Base


class TenantORM(Base):
    """Tenant account persistence"""
    __tablename__ = "tenants"
    __table_args__ = (
        Index("idx_tenant_email", "email", unique=True),
        Index("idx_tenant_api_key", "api_key", unique=True),
        {"schema": "public"},
    )

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    plan = Column(String(50), nullable=False, default="starter")
    api_key = Column(String(255), nullable=False, unique=True)
    hashed_password = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow)
    rate_limit_per_minute = Column(Integer, default=60)
    storage_limit_mb = Column(Integer, default=1000)
    max_attackers = Column(Integer, default=5)
    feature_flags = Column(JSON, default=dict)

    stats = relationship("TenantStatsORM", back_populates="tenant", uselist=False)
    sessions = relationship("SessionORM", back_populates="tenant")
    reports = relationship("ReportORM", back_populates="tenant")


class TenantStatsORM(Base):
    """Tenant usage statistics"""
    __tablename__ = "tenant_stats"
    __table_args__ = (
        Index("idx_stats_tenant", "tenant_id"),
        {"schema": "public"},
    )

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("public.tenants.id"), nullable=False)
    active_sessions = Column(Integer, default=0)
    total_attacks_detected = Column(Integer, default=0)
    storage_used_mb = Column(Float, default=0.0)
    api_calls_this_month = Column(Integer, default=0)
    rate_limit_remaining = Column(Integer, default=60)
    top_techniques = Column(JSON, default=list)
    last_updated = Column(DateTime, default=datetime.utcnow)

    tenant = relationship("TenantORM", back_populates="stats")


class SessionORM(Base):
    """Attack session persistence with tenant isolation"""
    __tablename__ = "sessions"
    __table_args__ = (
        Index("idx_session_tenant", "tenant_id"),
        Index("idx_session_attacker", "attacker_id"),
        {"schema": "public"},
    )

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("public.tenants.id"), nullable=False)
    attacker_id = Column(String(255), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    status = Column(String(50), default="active")
    techniques_detected = Column(JSON, default=list)
    tactics_detected = Column(JSON, default=list)
    max_severity = Column(String(50), default="INFO")

    tenant = relationship("TenantORM", back_populates="sessions")
    events = relationship("EventORM", back_populates="session")
    findings = relationship("FindingORM", back_populates="session")


class EventORM(Base):
    """Security event persistence"""
    __tablename__ = "events"
    __table_args__ = (
        Index("idx_event_tenant", "tenant_id"),
        Index("idx_event_session", "session_id"),
        Index("idx_event_time", "timestamp"),
        {"schema": "public"},
    )

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("public.tenants.id"), nullable=False)
    session_id = Column(String(36), ForeignKey("public.sessions.id"), nullable=False)
    attacker_id = Column(String(255), nullable=False)
    event_type = Column(String(100), nullable=False)
    technique_id = Column(String(50), nullable=True)
    tactic = Column(String(100), nullable=True)
    severity = Column(String(50), default="INFO")
    description = Column(Text, nullable=True)
    source_ip = Column(String(50), nullable=True)
    target = Column(String(255), nullable=True)
    raw_data = Column(JSON, default=dict)
    timestamp = Column(DateTime, default=datetime.utcnow)

    session = relationship("SessionORM", back_populates="events")


class FindingORM(Base):
    """Report finding persistence"""
    __tablename__ = "findings"
    __table_args__ = (
        Index("idx_finding_session", "session_id"),
        {"schema": "public"},
    )

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String(36), ForeignKey("public.sessions.id"), nullable=False)
    finding_id = Column(String(50), nullable=False)
    technique_id = Column(String(50), nullable=True)
    technique_name = Column(String(255), nullable=True)
    severity = Column(String(50), nullable=False)
    description = Column(Text, nullable=False)
    evidence = Column(Text, nullable=True)
    tactic = Column(String(100), nullable=True)
    recommendation = Column(Text, nullable=True)
    cvss_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("SessionORM", back_populates="findings")


class ReportORM(Base):
    """Generated report persistence"""
    __tablename__ = "reports"
    __table_args__ = (
        Index("idx_report_tenant", "tenant_id"),
        {"schema": "public"},
    )

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("public.tenants.id"), nullable=False)
    report_id = Column(String(100), nullable=False, unique=True)
    session_id = Column(String(36), nullable=False)
    generated_at = Column(DateTime, default=datetime.utcnow)
    risk_rating = Column(String(50), nullable=True)
    findings_count = Column(Integer, default=0)
    pdf_path = Column(String(500), nullable=True)
    executive_summary = Column(Text, nullable=True)

    tenant = relationship("TenantORM", back_populates="reports")

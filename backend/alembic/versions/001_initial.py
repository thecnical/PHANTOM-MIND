"""
PHANTOM MIND v6.0 - Initial Database Migration
Creates all ORM tables for tenants, sessions, events, findings, and reports

Revision ID: 001
Revises:
Create Date: 2025-01-15

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Tenants table
    op.create_table(
        'tenants',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('api_key', sa.String(255), nullable=False, unique=True),
        sa.Column('plan', sa.String(50), nullable=False, server_default='starter'),
        sa.Column('is_active', sa.Boolean, nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_tenants_api_key', 'tenants', ['api_key'])
    op.create_index('ix_tenants_email', 'tenants', ['email'])
    
    # Sessions table
    op.create_table(
        'sessions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('tenant_id', sa.String(36), sa.ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False),
        sa.Column('status', sa.String(50), nullable=False, server_default='active'),
        sa.Column('started_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('ended_at', sa.DateTime, nullable=True),
        sa.Column('tactics_detected', postgresql.ARRAY(sa.String), nullable=True),
        sa.Column('techniques_detected', postgresql.ARRAY(sa.String), nullable=True),
        sa.Column('attacker_profile', sa.JSON, nullable=True),
    )
    op.create_index('ix_sessions_tenant_id', 'sessions', ['tenant_id'])
    op.create_index('ix_sessions_status', 'sessions', ['status'])
    
    # Events table
    op.create_table(
        'events',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('session_id', sa.String(36), sa.ForeignKey('sessions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('tenant_id', sa.String(36), sa.ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False),
        sa.Column('event_type', sa.String(100), nullable=False),
        sa.Column('timestamp', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('source_ip', sa.String(45), nullable=True),
        sa.Column('target', sa.String(255), nullable=True),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('severity', sa.String(20), nullable=False, server_default='INFO'),
        sa.Column('technique_id', sa.String(20), nullable=True),
        sa.Column('technique_name', sa.String(100), nullable=True),
        sa.Column('tactic', sa.String(100), nullable=True),
        sa.Column('raw_data', sa.JSON, nullable=True),
    )
    op.create_index('ix_events_session_id', 'events', ['session_id'])
    op.create_index('ix_events_tenant_id', 'events', ['tenant_id'])
    op.create_index('ix_events_timestamp', 'events', ['timestamp'])
    
    # Findings table
    op.create_table(
        'findings',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('session_id', sa.String(36), sa.ForeignKey('sessions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('tenant_id', sa.String(36), sa.ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False),
        sa.Column('finding_id', sa.String(50), nullable=False),
        sa.Column('technique_id', sa.String(20), nullable=True),
        sa.Column('technique_name', sa.String(100), nullable=True),
        sa.Column('severity', sa.String(20), nullable=False),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('evidence', sa.Text, nullable=True),
        sa.Column('tactic', sa.String(100), nullable=True),
        sa.Column('recommendation', sa.Text, nullable=True),
        sa.Column('cvss_score', sa.Float, nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_findings_session_id', 'findings', ['session_id'])
    op.create_index('ix_findings_severity', 'findings', ['severity'])
    
    # Reports table
    op.create_table(
        'reports',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('session_id', sa.String(36), sa.ForeignKey('sessions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('tenant_id', sa.String(36), sa.ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False),
        sa.Column('report_id', sa.String(50), nullable=False, unique=True),
        sa.Column('report_type', sa.String(50), nullable=False),
        sa.Column('content', sa.JSON, nullable=True),
        sa.Column('pdf_bytes', sa.LargeBinary, nullable=True),
        sa.Column('generated_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_reports_tenant_id', 'reports', ['tenant_id'])
    op.create_index('ix_reports_session_id', 'reports', ['session_id'])
    
    # Compliance Controls table
    op.create_table(
        'compliance_controls',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('control_id', sa.String(50), nullable=False),
        sa.Column('framework', sa.String(50), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('status', sa.String(50), nullable=False, server_default='pending_review'),
        sa.Column('evidence', postgresql.ARRAY(sa.String), nullable=True),
        sa.Column('notes', sa.Text, nullable=True),
        sa.Column('last_reviewed_at', sa.DateTime, nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_compliance_controls_framework', 'compliance_controls', ['framework'])
    op.create_index('ix_compliance_controls_status', 'compliance_controls', ['status'])
    
    # Audit Logs table
    op.create_table(
        'audit_logs',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('tenant_id', sa.String(36), sa.ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False),
        sa.Column('action', sa.String(100), nullable=False),
        sa.Column('performed_by', sa.String(100), nullable=False),
        sa.Column('details', sa.JSON, nullable=True),
        sa.Column('timestamp', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_audit_logs_tenant_id', 'audit_logs', ['tenant_id'])
    op.create_index('ix_audit_logs_timestamp', 'audit_logs', ['timestamp'])
    
    # Defense Actions table
    op.create_table(
        'defense_actions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('action_id', sa.String(50), nullable=False, unique=True),
        sa.Column('rule_id', sa.String(50), nullable=False),
        sa.Column('session_id', sa.String(50), nullable=False),
        sa.Column('action_type', sa.String(50), nullable=False),
        sa.Column('target', sa.String(255), nullable=False),
        sa.Column('status', sa.String(50), nullable=False),
        sa.Column('result', sa.Text, nullable=True),
        sa.Column('triggered_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('completed_at', sa.DateTime, nullable=True),
        sa.Column('rollback_action_id', sa.String(50), nullable=True),
    )
    op.create_index('ix_defense_actions_session_id', 'defense_actions', ['session_id'])
    op.create_index('ix_defense_actions_status', 'defense_actions', ['status'])


def downgrade() -> None:
    op.drop_table('defense_actions')
    op.drop_table('audit_logs')
    op.drop_table('compliance_controls')
    op.drop_table('reports')
    op.drop_table('findings')
    op.drop_table('events')
    op.drop_table('sessions')
    op.drop_table('tenants')

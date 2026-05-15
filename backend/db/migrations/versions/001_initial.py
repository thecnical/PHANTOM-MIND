"""
PHANTOM MIND v2.0 - Initial Migration
Create initial database tables
"""

from alembic import op
import sqlalchemy as sa

revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    """Create initial tables"""
    op.create_table(
        'attackers',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('attacker_id', sa.String(), unique=True, nullable=False),
        sa.Column('first_seen', sa.DateTime(), nullable=False),
        sa.Column('action_count', sa.Integer(), default=0),
        sa.Column('last_action', sa.DateTime(), nullable=True),
        sa.Column('ip', sa.String(), nullable=True),
        sa.Column('score', sa.Float(), default=0.0),
    )
    
    op.create_table(
        'alerts',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('level', sa.String(), nullable=False),
        sa.Column('message', sa.String(), nullable=False),
        sa.Column('attacker_id', sa.String(), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=False),
        sa.Column('type', sa.String(), nullable=True),
        sa.Column('acknowledged', sa.Boolean(), default=False),
        sa.Column('acknowledged_at', sa.DateTime(), nullable=True),
    )
    
    op.create_table(
        'snapshots',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('snapshot_id', sa.String(), unique=True, nullable=False),
        sa.Column('attacker_id', sa.String(), nullable=False),
        sa.Column('timestamp', sa.DateTime(), nullable=False),
        sa.Column('profile_data', sa.JSON(), nullable=True),
        sa.Column('frozen_at', sa.DateTime(), nullable=False),
        sa.Column('expires_at', sa.DateTime(), nullable=False),
        sa.Column('state', sa.String(), default='frozen'),
    )


def downgrade():
    """Drop initial tables"""
    op.drop_table('snapshots')
    op.drop_table('alerts')
    op.drop_table('attackers')

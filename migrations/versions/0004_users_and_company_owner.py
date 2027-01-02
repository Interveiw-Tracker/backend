"""add users, refresh tokens and an owner for each company"""

import sqlalchemy as sa
from alembic import op


revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('password_hash', sa.String(), nullable=False),
        sa.Column('first_name', sa.String(), nullable=False),
        sa.Column('last_name', sa.String(), server_default='', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_login_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("btrim(first_name) <> ''", name='users_first_name_not_blank'),
        sa.UniqueConstraint('email', name='users_email_key'),
    )
    op.create_table(
        'refresh_tokens',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('token_hash', sa.String(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('token_hash', name='refresh_tokens_token_hash_key'),
    )
    op.create_index('ix_refresh_tokens_user_id', 'refresh_tokens', ['user_id'])
    # Companies already saved have no owner until the first user signs up.
    op.add_column('company', sa.Column('user_id', sa.Integer(), nullable=True))
    op.create_foreign_key(
        'company_user_id_fkey', 'company', 'users', ['user_id'], ['id'], ondelete='CASCADE'
    )
    op.create_index('ix_company_user_id', 'company', ['user_id'])


def downgrade() -> None:
    op.drop_column('company', 'user_id')
    op.drop_table('refresh_tokens')
    op.drop_table('users')

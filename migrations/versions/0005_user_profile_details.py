"""add the profile details entered at sign up"""

import sqlalchemy as sa
from alembic import op


revision = '0005'
down_revision = '0004'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('app_user', sa.Column('phone', sa.String(), server_default='', nullable=False))
    op.add_column('app_user', sa.Column('job_title', sa.String(), server_default='', nullable=False))
    op.add_column('app_user', sa.Column('current_company', sa.String(), server_default='', nullable=False))
    op.add_column('app_user', sa.Column('experience_years', sa.Numeric(4, 1), nullable=True))
    op.add_column('app_user', sa.Column('current_ctc', sa.Numeric(6, 2), nullable=True))
    op.add_column('app_user', sa.Column('expected_ctc', sa.Numeric(6, 2), nullable=True))
    op.create_check_constraint('app_user_experience_years_not_negative', 'app_user', 'experience_years >= 0')
    op.create_check_constraint('app_user_current_ctc_not_negative', 'app_user', 'current_ctc >= 0')
    op.create_check_constraint('app_user_expected_ctc_not_negative', 'app_user', 'expected_ctc >= 0')


def downgrade() -> None:
    for column in ('phone', 'job_title', 'current_company', 'experience_years', 'current_ctc', 'expected_ctc'):
        op.drop_column('app_user', column)

"""name the company and interview round tables, and everything on them, in the plural"""

from alembic import op


revision = '0006'
down_revision = '0005'
branch_labels = None
depends_on = None

TABLES = [('company', 'companies'), ('interview_round', 'interview_rounds')]
CONSTRAINTS = {
    'companies': [
        ('company_pkey', 'companies_pkey'),
        ('company_user_id_fkey', 'companies_user_id_fkey'),
        ('company_name_not_blank', 'companies_name_not_blank'),
        ('company_status', 'companies_status'),
        ('company_work_mode', 'companies_work_mode'),
        ('company_contacted_via', 'companies_contacted_via'),
        ('company_source', 'companies_source'),
    ],
    'interview_rounds': [
        ('interview_round_pkey', 'interview_rounds_pkey'),
        ('interview_round_company_id_fkey', 'interview_rounds_company_id_fkey'),
        ('interview_round_type', 'interview_rounds_type'),
        ('interview_round_result', 'interview_rounds_result'),
    ],
}
INDEXES = [
    ('ix_company_user_id', 'ix_companies_user_id'),
    ('ix_interview_round_company_id', 'ix_interview_rounds_company_id'),
]
SEQUENCES = [('company_id_seq', 'companies_id_seq'), ('interview_round_id_seq', 'interview_rounds_id_seq')]


def upgrade() -> None:
    for old, new in TABLES:
        op.rename_table(old, new)
    for table, names in CONSTRAINTS.items():
        for old, new in names:
            op.execute(f'ALTER TABLE {table} RENAME CONSTRAINT {old} TO {new}')
    for old, new in INDEXES:
        op.execute(f'ALTER INDEX {old} RENAME TO {new}')
    for old, new in SEQUENCES:
        op.execute(f'ALTER SEQUENCE {old} RENAME TO {new}')


def downgrade() -> None:
    for old, new in SEQUENCES:
        op.execute(f'ALTER SEQUENCE {new} RENAME TO {old}')
    for old, new in INDEXES:
        op.execute(f'ALTER INDEX {new} RENAME TO {old}')
    for table, names in CONSTRAINTS.items():
        for old, new in names:
            op.execute(f'ALTER TABLE {table} RENAME CONSTRAINT {new} TO {old}')
    for old, new in TABLES:
        op.rename_table(new, old)

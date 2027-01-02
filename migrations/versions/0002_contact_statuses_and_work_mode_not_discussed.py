"""split the Call received status by channel and allow an undiscussed work mode"""

from alembic import op


revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None

LATER = "'In process', 'Awaiting response', 'Offer', 'Rejected', 'Declined', 'No response'"


def _replace_check(column: str, allowed: str, default: str, update: str) -> None:
    op.drop_constraint(f'company_{column}', 'company', type_='check')
    op.execute(update)
    op.create_check_constraint(f'company_{column}', 'company', f'{column} IN ({allowed})')
    op.alter_column('company', column, server_default=default)


def upgrade() -> None:
    _replace_check(
        'status', f"'Received Phone call', 'Reached out', {LATER}", 'Received Phone call',
        "UPDATE company SET status = CASE WHEN contacted_via = 'Phone call' THEN 'Received Phone call' "
        "ELSE 'Reached out' END WHERE status = 'Call received'",
    )
    # Recorded work modes are kept; only new Companies start as not discussed.
    op.drop_constraint('company_work_mode', 'company', type_='check')
    op.create_check_constraint(
        'company_work_mode', 'company', "work_mode IN ('Not discussed', 'Onsite', 'Hybrid', 'Remote')"
    )
    op.alter_column('company', 'work_mode', server_default='Not discussed')


def downgrade() -> None:
    _replace_check(
        'status', f"'Call received', {LATER}", 'Call received',
        "UPDATE company SET status = 'Call received' WHERE status IN ('Received Phone call', 'Reached out')",
    )
    # The old schema cannot say "not discussed", so those fall back to its default.
    _replace_check(
        'work_mode', "'Onsite', 'Hybrid', 'Remote'", 'Hybrid',
        "UPDATE company SET work_mode = 'Hybrid' WHERE work_mode = 'Not discussed'",
    )

"""replace the round results with Positive, Hold and Negative"""

from alembic import op


revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None

RENAMED = {'Cleared': 'Positive', 'Awaiting result': 'Hold', 'Not cleared': 'Negative'}


def _rename(results: dict[str, str]) -> None:
    op.drop_constraint('interview_round_result', 'interview_round', type_='check')
    for old, new in results.items():
        op.execute(f"UPDATE interview_round SET result = '{new}' WHERE result = '{old}'")
    allowed = ', '.join(f"'{result}'" for result in ['Scheduled', *results.values()])
    op.create_check_constraint('interview_round_result', 'interview_round', f'result IN ({allowed})')


def upgrade() -> None:
    _rename(RENAMED)


def downgrade() -> None:
    _rename({new: old for old, new in RENAMED.items()})

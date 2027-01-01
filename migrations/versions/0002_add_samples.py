"""add the five samples"""

from datetime import date, timedelta

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

company = sa.table(
    "company",
    *(
        sa.column(name)
        for name in (
            "id", "name", "role", "status", "location", "work_mode", "recruiter_name", "contacted_via",
            "phone", "email", "source", "salary_discussed", "will_get_back", "next_action",
            "jd_text", "is_sample",
        )
    ),
    sa.column("contacted_on", sa.Date),
    sa.column("current_ctc", sa.Numeric),
    sa.column("expected_ctc", sa.Numeric),
    sa.column("offered_ctc", sa.Numeric),
    sa.column("tentative_date", sa.Date),
)
interview_round = sa.table(
    "interview_round",
    sa.column("company_id"),
    sa.column("round_type"),
    sa.column("result"),
    sa.column("round_date", sa.Date),
    sa.column("questions_asked"),
)

# number, name, role, status, recruiter, channel, source, salary, offered, tentative (days), rounds
SAMPLES = [
    (1, "Sample Labs", "React developer", "In process", "Asha (sample)", "Email", "LinkedIn", "11.5", None, 2,
     [("HR screen", -2, "Cleared", ""), ("Technical", 2, "Scheduled", "")]),
    (2, "Example Soft", "Frontend engineer", "Awaiting response", "Ravi (sample)", "LinkedIn", "Referral", "12", None, None,
     [("Online assessment / coding", -4, "Awaiting result", "Debounce, closures")]),
    (3, "Demo Systems", "UI developer", "Offer", "Neha (sample)", "Phone call", "Consultancy", "12", 11.8, None,
     [("HR final", -5, "Cleared", "")]),
    (4, "Placeholder Tech", "Full stack developer", "Rejected", "Imran (sample)", "Email", "Naukri", "10", None, None,
     [("Technical", -8, "Not cleared", "Event loop, useMemo")]),
    (5, "Mock Digital", "Software engineer", "Call received", "Priya (sample)", "LinkedIn", "LinkedIn", "", None, None,
     []),
]


def day(offset: int) -> date:
    return date.today() + timedelta(days=offset)


def upgrade() -> None:
    connection = op.get_bind()
    # The list shows the highest id first, so insert the last sample first.
    for number, name, role, status, recruiter, channel, source, salary, offered, tentative, rounds in reversed(SAMPLES):
        company_id = connection.execute(
            sa.insert(company)
            .values(
                name=name,
                role=role,
                status=status,
                location="Bengaluru",
                work_mode="Hybrid",
                recruiter_name=recruiter,
                contacted_via=channel,
                phone=f"+91 00000 0000{number}",
                email=f"hr{number}@example.com",
                source=source,
                contacted_on=day(-number * 3),
                salary_discussed=salary,
                current_ctc=8,
                expected_ctc=12,
                offered_ctc=offered,
                tentative_date=day(tentative) if tentative is not None else None,
                will_get_back=number == 5,
                next_action="Follow up" if tentative is not None else "",
                jd_text="Sample job description: build and maintain React interfaces, work with REST APIs.",
                is_sample=True,
            )
            .returning(sa.column("id"))
        ).scalar_one()
        for round_type, offset, result, questions in rounds:
            connection.execute(
                sa.insert(interview_round).values(
                    company_id=company_id,
                    round_type=round_type,
                    result=result,
                    round_date=day(offset),
                    questions_asked=questions,
                )
            )


def downgrade() -> None:
    op.execute("DELETE FROM company WHERE is_sample")

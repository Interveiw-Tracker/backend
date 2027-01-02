from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.companies.model import Company
from app.interview_rounds.model import InterviewRound


async def get(session: AsyncSession, user_id: int, round_id: int) -> InterviewRound | None:
    # A round belongs to whoever owns its Company.
    statement = (
        select(InterviewRound)
        .join(Company, InterviewRound.company_id == Company.id)
        .where(InterviewRound.id == round_id, Company.user_id == user_id)
    )
    return (await session.execute(statement)).scalar_one_or_none()


async def apply(round_: InterviewRound, changes: dict[str, object]) -> None:
    for field, value in changes.items():
        setattr(round_, field, value)


async def delete(session: AsyncSession, round_: InterviewRound) -> None:
    await session.delete(round_)


async def add(session: AsyncSession, round_: InterviewRound) -> None:
    session.add(round_)

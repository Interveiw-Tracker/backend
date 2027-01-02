from sqlalchemy.ext.asyncio import AsyncSession

from app.interview_round.model import InterviewRound


async def get(session: AsyncSession, round_id: int) -> InterviewRound | None:
    return await session.get(InterviewRound, round_id)


async def apply(round_: InterviewRound, changes: dict[str, object]) -> None:
    for field, value in changes.items():
        setattr(round_, field, value)


async def delete(session: AsyncSession, round_: InterviewRound) -> None:
    await session.delete(round_)


async def add(session: AsyncSession, round_: InterviewRound) -> None:
    session.add(round_)

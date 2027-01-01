from sqlalchemy.ext.asyncio import AsyncSession

from app.interview_round import repository
from app.interview_round.model import InterviewRound
from app.interview_round.schema import RoundUpdate


class RoundNotFound(Exception):
    pass


async def update_round(session: AsyncSession, round_id: int, data: RoundUpdate) -> InterviewRound:
    round_ = await repository.get(session, round_id)
    if round_ is None:
        raise RoundNotFound
    await repository.apply(round_, data.model_dump(exclude_unset=True))
    await session.commit()
    return round_

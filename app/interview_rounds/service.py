from sqlalchemy.ext.asyncio import AsyncSession

from app.companies import service as companies_service
from app.interview_rounds import repository
from app.interview_rounds.model import InterviewRound
from app.interview_rounds.schema import RoundSchedule, RoundUpdate


class RoundNotFound(Exception):
    pass


async def update_round(session: AsyncSession, user_id: int, round_id: int, data: RoundUpdate) -> InterviewRound:
    round_ = await repository.get(session, user_id, round_id)
    if round_ is None:
        raise RoundNotFound
    await repository.apply(round_, data.model_dump(exclude_unset=True))
    await session.commit()
    return round_


async def delete_round(session: AsyncSession, user_id: int, round_id: int) -> None:
    round_ = await repository.get(session, user_id, round_id)
    if round_ is None:
        raise RoundNotFound
    await repository.delete(session, round_)
    await session.commit()


async def schedule(session: AsyncSession, user_id: int, company_id: int, data: RoundSchedule) -> InterviewRound:
    await companies_service.mark_scheduled(session, user_id, company_id)
    round_ = InterviewRound(company_id=company_id, **data.model_dump())
    await repository.add(session, round_)
    await session.commit()
    return round_

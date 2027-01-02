from sqlalchemy.ext.asyncio import AsyncSession

from app.company import service as company_service
from app.interview_round import repository
from app.interview_round.model import InterviewRound, Result
from app.interview_round.schema import RoundSchedule, RoundUpdate


class RoundNotFound(Exception):
    pass


async def update_round(session: AsyncSession, round_id: int, data: RoundUpdate) -> InterviewRound:
    round_ = await repository.get(session, round_id)
    if round_ is None:
        raise RoundNotFound
    await repository.apply(round_, data.model_dump(exclude_unset=True))
    await session.commit()
    return round_


async def delete_round(session: AsyncSession, round_id: int) -> None:
    round_ = await repository.get(session, round_id)
    if round_ is None:
        raise RoundNotFound
    await repository.delete(session, round_)
    await session.commit()


async def schedule(session: AsyncSession, company_id: int, data: RoundSchedule) -> InterviewRound:
    await company_service.mark_scheduled(session, company_id)
    round_ = InterviewRound(
        company_id=company_id,
        result=Result.SCHEDULED,
        questions_asked="",
        feedback="",
        topics_to_revise="",
        **data.model_dump(),
    )
    await repository.add(session, round_)
    await session.commit()
    return round_

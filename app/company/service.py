from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.company import repository
from app.company.model import Company, Status
from app.company.schema import CompanyCreate, CompanyUpdate
from app.interview_round.model import InterviewRound


class CompanyNotFound(Exception):
    pass


async def list_companies(session: AsyncSession) -> Sequence[Company]:
    return await repository.list_with_rounds(session)


async def get_company(session: AsyncSession, company_id: int) -> Company:
    company = await repository.get_with_rounds(session, company_id)
    if company is None:
        raise CompanyNotFound
    return company


async def create_company(session: AsyncSession, data: CompanyCreate) -> Company:
    rounds = [InterviewRound(**round_.model_dump()) for round_ in data.rounds]
    company = Company(**data.model_dump(exclude={"rounds"}), rounds=rounds)
    await repository.add(session, company)
    await session.commit()
    return company


async def update_company(session: AsyncSession, company_id: int, data: CompanyUpdate) -> Company:
    company = await get_company(session, company_id)
    await repository.apply(company, data.model_dump(exclude_unset=True))
    await session.commit()
    return company


async def delete_company(session: AsyncSession, company_id: int) -> None:
    # The rounds are already loaded, so the relationship cascade deletes them too.
    await repository.delete(session, await get_company(session, company_id))
    await session.commit()


async def mark_scheduled(session: AsyncSession, company_id: int) -> None:
    """Apply what scheduling an interview means for a Company. The caller commits."""
    company = await get_company(session, company_id)
    changes: dict[str, object] = {"will_get_back": False}
    if company.status in (Status.CALL_RECEIVED, Status.AWAITING_RESPONSE, Status.NO_RESPONSE):
        changes["status"] = Status.IN_PROCESS
    await repository.apply(company, changes)

from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.companies import repository
from app.companies.model import CONTACT_STATUSES, Channel, Company, Status
from app.companies.schema import CompanyCreate, CompanyUpdate
from app.interview_rounds.model import InterviewRound


class CompanyNotFound(Exception):
    pass


async def list_companies(session: AsyncSession, user_id: int) -> Sequence[Company]:
    return await repository.list_with_rounds(session, user_id)


async def get_company(session: AsyncSession, user_id: int, company_id: int) -> Company:
    """Someone else's Company is reported as not found, like one that does not exist."""
    company = await repository.get_with_rounds(session, user_id, company_id)
    if company is None:
        raise CompanyNotFound
    return company


async def create_company(session: AsyncSession, user_id: int, data: CompanyCreate) -> Company:
    rounds = [InterviewRound(**round_.model_dump()) for round_ in data.rounds]
    status = data.status or (
        Status.RECEIVED_PHONE_CALL if data.contacted_via == Channel.PHONE_CALL else Status.REACHED_OUT
    )
    fields = data.model_dump(exclude={"rounds", "status"})
    company = Company(**fields, user_id=user_id, status=status, rounds=rounds)
    await repository.add(session, company)
    await session.commit()
    return company


async def update_company(session: AsyncSession, user_id: int, company_id: int, data: CompanyUpdate) -> Company:
    company = await get_company(session, user_id, company_id)
    await repository.apply(company, data.model_dump(exclude_unset=True))
    await session.commit()
    return company


async def delete_company(session: AsyncSession, user_id: int, company_id: int) -> None:
    # The rounds are already loaded, so the relationship cascade deletes them too.
    await repository.delete(session, await get_company(session, user_id, company_id))
    await session.commit()


async def claim_ownerless(session: AsyncSession, user_id: int) -> None:
    """Give a User every Company that has no owner. The caller commits."""
    await repository.set_owner_where_none(session, user_id)


async def mark_scheduled(session: AsyncSession, user_id: int, company_id: int) -> None:
    """Apply what scheduling an interview means for a Company. The caller commits."""
    company = await get_company(session, user_id, company_id)
    changes: dict[str, object] = {"will_get_back": False}
    if company.status in (*CONTACT_STATUSES, Status.AWAITING_RESPONSE, Status.NO_RESPONSE):
        changes["status"] = Status.IN_PROCESS
    await repository.apply(company, changes)

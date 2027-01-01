from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.company import repository
from app.company.model import Company
from app.company.schema import CompanyCreate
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

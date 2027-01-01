from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.company import repository
from app.company.model import Company


class CompanyNotFound(Exception):
    pass


async def list_companies(session: AsyncSession) -> Sequence[Company]:
    return await repository.list_with_rounds(session)


async def get_company(session: AsyncSession, company_id: int) -> Company:
    company = await repository.get_with_rounds(session, company_id)
    if company is None:
        raise CompanyNotFound
    return company


async def remove_samples(session: AsyncSession) -> None:
    await repository.delete_samples(session)
    await session.commit()

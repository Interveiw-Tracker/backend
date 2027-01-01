from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.company.model import Company


async def list_with_rounds(session: AsyncSession) -> Sequence[Company]:
    statement = select(Company).options(selectinload(Company.rounds)).order_by(Company.id.desc())
    return (await session.execute(statement)).scalars().all()


async def get_with_rounds(session: AsyncSession, company_id: int) -> Company | None:
    return await session.get(Company, company_id, options=[selectinload(Company.rounds)])


async def add(session: AsyncSession, company: Company) -> None:
    session.add(company)

from collections.abc import Sequence

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.companies.model import Company


async def list_with_rounds(session: AsyncSession, user_id: int) -> Sequence[Company]:
    statement = (
        select(Company)
        .where(Company.user_id == user_id)
        .options(selectinload(Company.rounds))
        .order_by(Company.id.desc())
    )
    return (await session.execute(statement)).scalars().all()


async def get_with_rounds(session: AsyncSession, user_id: int, company_id: int) -> Company | None:
    statement = (
        select(Company)
        .where(Company.id == company_id, Company.user_id == user_id)
        .options(selectinload(Company.rounds))
    )
    return (await session.execute(statement)).scalar_one_or_none()


async def set_owner_where_none(session: AsyncSession, user_id: int) -> None:
    await session.execute(update(Company).where(Company.user_id.is_(None)).values(user_id=user_id))


async def add(session: AsyncSession, company: Company) -> None:
    session.add(company)


async def apply(company: Company, changes: dict[str, object]) -> None:
    for field, value in changes.items():
        setattr(company, field, value)


async def delete(session: AsyncSession, company: Company) -> None:
    await session.delete(company)

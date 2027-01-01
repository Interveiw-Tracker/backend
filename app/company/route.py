from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.company import service
from app.company.model import Company
from app.company.schema import CompanyRead
from app.core.database import get_session

router = APIRouter(prefix="/api/companies", tags=["companies"])
samples_router = APIRouter(prefix="/api/samples", tags=["samples"])

Session = Annotated[AsyncSession, Depends(get_session)]


@router.get("", response_model=list[CompanyRead])
async def list_companies(session: Session) -> Sequence[Company]:
    return await service.list_companies(session)


@router.get("/{company_id}", response_model=CompanyRead)
async def get_company(company_id: int, session: Session) -> Company:
    try:
        return await service.get_company(session, company_id)
    except service.CompanyNotFound:
        raise HTTPException(status_code=404, detail="Company not found")


@samples_router.delete("", status_code=204)
async def remove_samples(session: Session) -> None:
    await service.remove_samples(session)

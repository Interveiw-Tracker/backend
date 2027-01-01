from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.company import service
from app.company.model import Company
from app.company.schema import CompanyCreate, CompanyRead, CompanyUpdate
from app.core.database import get_session

router = APIRouter(prefix="/api/companies", tags=["companies"])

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


@router.post("", response_model=CompanyRead, status_code=201)
async def create_company(data: CompanyCreate, session: Session) -> Company:
    return await service.create_company(session, data)


@router.patch("/{company_id}", response_model=CompanyRead)
async def update_company(company_id: int, data: CompanyUpdate, session: Session) -> Company:
    try:
        return await service.update_company(session, company_id, data)
    except service.CompanyNotFound:
        raise HTTPException(status_code=404, detail="Company not found")


@router.delete("/{company_id}", status_code=204)
async def delete_company(company_id: int, session: Session) -> None:
    try:
        await service.delete_company(session, company_id)
    except service.CompanyNotFound:
        raise HTTPException(status_code=404, detail="Company not found")

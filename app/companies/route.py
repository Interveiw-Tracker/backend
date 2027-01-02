from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.companies import service
from app.companies.model import Company
from app.companies.schema import CompanyCreate, CompanyRead, CompanyUpdate
from app.core.auth import CurrentUserId
from app.core.database import get_session

router = APIRouter(prefix="/api/companies", tags=["companies"])

Session = Annotated[AsyncSession, Depends(get_session)]


@router.get("", response_model=list[CompanyRead])
async def list_companies(user_id: CurrentUserId, session: Session) -> Sequence[Company]:
    return await service.list_companies(session, user_id)


@router.get("/{company_id}", response_model=CompanyRead)
async def get_company(company_id: int, user_id: CurrentUserId, session: Session) -> Company:
    try:
        return await service.get_company(session, user_id, company_id)
    except service.CompanyNotFound:
        raise HTTPException(status_code=404, detail="Company not found")


@router.post("", response_model=CompanyRead, status_code=201)
async def create_company(data: CompanyCreate, user_id: CurrentUserId, session: Session) -> Company:
    return await service.create_company(session, user_id, data)


@router.patch("/{company_id}", response_model=CompanyRead)
async def update_company(
    company_id: int, data: CompanyUpdate, user_id: CurrentUserId, session: Session
) -> Company:
    try:
        return await service.update_company(session, user_id, company_id, data)
    except service.CompanyNotFound:
        raise HTTPException(status_code=404, detail="Company not found")


@router.delete("/{company_id}", status_code=204)
async def delete_company(company_id: int, user_id: CurrentUserId, session: Session) -> None:
    try:
        await service.delete_company(session, user_id, company_id)
    except service.CompanyNotFound:
        raise HTTPException(status_code=404, detail="Company not found")

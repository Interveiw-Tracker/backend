from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.companies.service import CompanyNotFound
from app.core.auth import CurrentUserId
from app.core.database import get_session
from app.interview_rounds import service
from app.interview_rounds.model import InterviewRound
from app.interview_rounds.schema import RoundRead, RoundSchedule, RoundUpdate

router = APIRouter(prefix="/api/rounds", tags=["rounds"])

company_rounds_router = APIRouter(prefix="/api/companies/{company_id}/rounds", tags=["rounds"])

Session = Annotated[AsyncSession, Depends(get_session)]


@router.patch("/{round_id}", response_model=RoundRead)
async def update_round(
    round_id: int, data: RoundUpdate, user_id: CurrentUserId, session: Session
) -> InterviewRound:
    try:
        return await service.update_round(session, user_id, round_id, data)
    except service.RoundNotFound:
        raise HTTPException(status_code=404, detail="Interview round not found")


@router.delete("/{round_id}", status_code=204)
async def delete_round(round_id: int, user_id: CurrentUserId, session: Session) -> None:
    try:
        await service.delete_round(session, user_id, round_id)
    except service.RoundNotFound:
        raise HTTPException(status_code=404, detail="Interview round not found")


@company_rounds_router.post("", response_model=RoundRead, status_code=201)
async def schedule_interview(
    company_id: int, data: RoundSchedule, user_id: CurrentUserId, session: Session
) -> InterviewRound:
    try:
        return await service.schedule(session, user_id, company_id, data)
    except CompanyNotFound:
        raise HTTPException(status_code=404, detail="Company not found")

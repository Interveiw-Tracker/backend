from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.interview_round import service
from app.interview_round.model import InterviewRound
from app.interview_round.schema import RoundRead, RoundUpdate

router = APIRouter(prefix="/api/rounds", tags=["rounds"])

Session = Annotated[AsyncSession, Depends(get_session)]


@router.patch("/{round_id}", response_model=RoundRead)
async def update_round(round_id: int, data: RoundUpdate, session: Session) -> InterviewRound:
    try:
        return await service.update_round(session, round_id, data)
    except service.RoundNotFound:
        raise HTTPException(status_code=404, detail="Interview round not found")

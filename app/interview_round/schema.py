from datetime import date, time

from pydantic import BaseModel, ConfigDict

from app.interview_round.model import Result, RoundType


class RoundCreate(BaseModel):
    round_type: RoundType = RoundType.HR_SCREEN
    result: Result = Result.SCHEDULED
    round_date: date | None = None
    round_time: time | None = None
    interviewer: str = ""
    venue: str = ""
    questions_asked: str = ""
    feedback: str = ""
    topics_to_revise: str = ""


class RoundRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    round_type: str
    result: str
    round_date: date | None
    round_time: time | None
    interviewer: str
    venue: str
    questions_asked: str
    feedback: str
    topics_to_revise: str

from datetime import date, time

from pydantic import BaseModel, ConfigDict

from app.core.schema import PartialUpdate
from app.interview_rounds.model import Result, RoundType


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


class RoundSchedule(BaseModel):
    round_type: RoundType = RoundType.HR_SCREEN
    result: Result = Result.SCHEDULED
    round_date: date
    round_time: time | None = None
    interviewer: str = ""
    venue: str = ""
    questions_asked: str = ""
    feedback: str = ""
    topics_to_revise: str = ""


class RoundUpdate(PartialUpdate):
    nullable = frozenset({"round_date", "round_time"})

    round_type: RoundType | None = None
    result: Result | None = None
    round_date: date | None = None
    round_time: time | None = None
    interviewer: str | None = None
    venue: str | None = None
    questions_asked: str | None = None
    feedback: str | None = None
    topics_to_revise: str | None = None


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

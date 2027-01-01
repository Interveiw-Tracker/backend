from datetime import date, time

from pydantic import BaseModel, ConfigDict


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

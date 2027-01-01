from datetime import date

from pydantic import BaseModel, ConfigDict

from app.interview_round.schema import RoundRead


class CompanyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    role: str
    status: str
    location: str
    work_mode: str
    recruiter_name: str
    contacted_via: str
    phone: str
    email: str
    source: str
    contacted_on: date | None
    salary_discussed: str
    current_ctc: float | None
    expected_ctc: float | None
    offered_ctc: float | None
    tentative_date: date | None
    will_get_back: bool
    next_action: str
    discussion_notes: str
    jd_text: str
    jd_link: str
    is_sample: bool
    rounds: list[RoundRead]

from datetime import date

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.company.model import Channel, Source, Status, WorkMode
from app.interview_round.schema import RoundCreate, RoundRead

# The database column holds at most four digits before the decimal point.
Lpa = Annotated[float, Field(ge=0, lt=10000)]


class CompanyCreate(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    role: str = ""
    status: Status = "Call received"
    location: str = ""
    work_mode: WorkMode = "Hybrid"
    recruiter_name: str = ""
    contacted_via: Channel = "Phone call"
    phone: str = ""
    email: str = ""
    source: Source = "Naukri"
    contacted_on: date | None = None
    salary_discussed: str = ""
    current_ctc: Lpa | None = None
    expected_ctc: Lpa | None = None
    offered_ctc: Lpa | None = None
    tentative_date: date | None = None
    will_get_back: bool = False
    next_action: str = ""
    discussion_notes: str = ""
    jd_text: str = ""
    jd_link: str = ""
    rounds: list[RoundCreate] = []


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
    rounds: list[RoundRead]

from datetime import date

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.company.model import Channel, Source, Status, WorkMode
from app.core.schema import PartialUpdate
from app.interview_round.schema import RoundCreate, RoundRead

# The largest value the Numeric(6, 2) column can hold.
Lpa = Annotated[float, Field(ge=0, le=9999.99)]


Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class CompanyCreate(BaseModel):
    name: Name
    role: str = ""
    status: Status | None = None  # Left out, it follows the channel.
    location: str = ""
    work_mode: WorkMode = WorkMode.NOT_DISCUSSED
    recruiter_name: str = ""
    contacted_via: Channel = Channel.PHONE_CALL
    phone: str = ""
    email: str = ""
    source: Source = Source.NAUKRI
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


class CompanyUpdate(PartialUpdate):
    nullable = frozenset({"contacted_on", "current_ctc", "expected_ctc", "offered_ctc", "tentative_date"})

    name: Name | None = None
    role: str | None = None
    status: Status | None = None
    location: str | None = None
    work_mode: WorkMode | None = None
    recruiter_name: str | None = None
    contacted_via: Channel | None = None
    phone: str | None = None
    email: str | None = None
    source: Source | None = None
    contacted_on: date | None = None
    salary_discussed: str | None = None
    current_ctc: Lpa | None = None
    expected_ctc: Lpa | None = None
    offered_ctc: Lpa | None = None
    tentative_date: date | None = None
    will_get_back: bool | None = None
    next_action: str | None = None
    discussion_notes: str | None = None
    jd_text: str | None = None
    jd_link: str | None = None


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

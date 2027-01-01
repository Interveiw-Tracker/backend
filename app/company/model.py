from datetime import date
from typing import TYPE_CHECKING, Literal, get_args

from sqlalchemy import CheckConstraint, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, one_of, text_column

if TYPE_CHECKING:
    from app.interview_round.model import InterviewRound

Status = Literal["Call received", "In process", "Awaiting response", "Offer", "Rejected", "Declined", "No response"]
WorkMode = Literal["Onsite", "Hybrid", "Remote"]
Channel = Literal["Phone call", "Email", "LinkedIn", "Naukri", "WhatsApp", "Other"]
Source = Literal["Naukri", "LinkedIn", "Referral", "Company site", "Consultancy", "Other"]

STATUSES = get_args(Status)
WORK_MODES = get_args(WorkMode)
CHANNELS = get_args(Channel)
SOURCES = get_args(Source)


class Company(Base):
    __tablename__ = "company"
    __table_args__ = (
        CheckConstraint("btrim(name) <> ''", name="company_name_not_blank"),
        one_of("status", STATUSES, "company_status"),
        one_of("work_mode", WORK_MODES, "company_work_mode"),
        one_of("contacted_via", CHANNELS, "company_contacted_via"),
        one_of("source", SOURCES, "company_source"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    role: Mapped[str] = text_column()
    status: Mapped[str] = mapped_column(String, default="Call received", server_default="Call received")
    location: Mapped[str] = text_column()
    work_mode: Mapped[str] = mapped_column(String, default="Hybrid", server_default="Hybrid")
    recruiter_name: Mapped[str] = text_column()
    contacted_via: Mapped[str] = mapped_column(String, default="Phone call", server_default="Phone call")
    phone: Mapped[str] = text_column()
    email: Mapped[str] = text_column()
    source: Mapped[str] = mapped_column(String, default="Naukri", server_default="Naukri")
    contacted_on: Mapped[date | None]
    salary_discussed: Mapped[str] = text_column()
    current_ctc: Mapped[float | None] = mapped_column(Numeric(6, 2, asdecimal=False))
    expected_ctc: Mapped[float | None] = mapped_column(Numeric(6, 2, asdecimal=False))
    offered_ctc: Mapped[float | None] = mapped_column(Numeric(6, 2, asdecimal=False))
    tentative_date: Mapped[date | None]
    will_get_back: Mapped[bool] = mapped_column(default=False, server_default="false")
    next_action: Mapped[str] = text_column()
    discussion_notes: Mapped[str] = text_column(Text)
    jd_text: Mapped[str] = text_column(Text)
    jd_link: Mapped[str] = text_column()

    rounds: Mapped[list["InterviewRound"]] = relationship(
        order_by="InterviewRound.id", cascade="all, delete-orphan", passive_deletes=True, lazy="raise"
    )

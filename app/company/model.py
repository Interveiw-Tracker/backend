from datetime import date
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, one_of, text_column

if TYPE_CHECKING:
    from app.interview_round.model import InterviewRound


class Status(StrEnum):
    CALL_RECEIVED = "Call received"
    IN_PROCESS = "In process"
    AWAITING_RESPONSE = "Awaiting response"
    OFFER = "Offer"
    REJECTED = "Rejected"
    DECLINED = "Declined"
    NO_RESPONSE = "No response"


class WorkMode(StrEnum):
    ONSITE = "Onsite"
    HYBRID = "Hybrid"
    REMOTE = "Remote"


class Channel(StrEnum):
    PHONE_CALL = "Phone call"
    EMAIL = "Email"
    LINKEDIN = "LinkedIn"
    NAUKRI = "Naukri"
    WHATSAPP = "WhatsApp"
    OTHER = "Other"


class Source(StrEnum):
    NAUKRI = "Naukri"
    LINKEDIN = "LinkedIn"
    REFERRAL = "Referral"
    COMPANY_SITE = "Company site"
    CONSULTANCY = "Consultancy"
    OTHER = "Other"


class Company(Base):
    __tablename__ = "company"
    __table_args__ = (
        CheckConstraint("btrim(name) <> ''", name="company_name_not_blank"),
        one_of("status", Status, "company_status"),
        one_of("work_mode", WorkMode, "company_work_mode"),
        one_of("contacted_via", Channel, "company_contacted_via"),
        one_of("source", Source, "company_source"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    role: Mapped[str] = text_column()
    status: Mapped[str] = mapped_column(String, default=Status.CALL_RECEIVED, server_default=Status.CALL_RECEIVED)
    location: Mapped[str] = text_column()
    work_mode: Mapped[str] = mapped_column(String, default=WorkMode.HYBRID, server_default=WorkMode.HYBRID)
    recruiter_name: Mapped[str] = text_column()
    contacted_via: Mapped[str] = mapped_column(String, default=Channel.PHONE_CALL, server_default=Channel.PHONE_CALL)
    phone: Mapped[str] = text_column()
    email: Mapped[str] = text_column()
    source: Mapped[str] = mapped_column(String, default=Source.NAUKRI, server_default=Source.NAUKRI)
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

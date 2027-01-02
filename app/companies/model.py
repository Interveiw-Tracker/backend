from datetime import date
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, one_of, text_column

if TYPE_CHECKING:
    from app.interview_rounds.model import InterviewRound


class Status(StrEnum):
    RECEIVED_PHONE_CALL = "Received Phone call"
    REACHED_OUT = "Reached out"
    IN_PROCESS = "In process"
    AWAITING_RESPONSE = "Awaiting response"
    OFFER = "Offer"
    REJECTED = "Rejected"
    DECLINED = "Declined"
    NO_RESPONSE = "No response"


class WorkMode(StrEnum):
    NOT_DISCUSSED = "Not discussed"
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


# The first contact, before any next step. Which one applies depends on the channel.
CONTACT_STATUSES = (Status.RECEIVED_PHONE_CALL, Status.REACHED_OUT)


class Company(Base):
    __tablename__ = "companies"
    __table_args__ = (
        CheckConstraint("btrim(name) <> ''", name="companies_name_not_blank"),
        one_of("status", Status, "companies_status"),
        one_of("work_mode", WorkMode, "companies_work_mode"),
        one_of("contacted_via", Channel, "companies_contacted_via"),
        one_of("source", Source, "companies_source"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    # Empty only for Companies saved before there was a login, until the first User signs up.
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String)
    role: Mapped[str] = text_column()
    status: Mapped[str] = mapped_column(String, default=Status.RECEIVED_PHONE_CALL, server_default=Status.RECEIVED_PHONE_CALL)
    location: Mapped[str] = text_column()
    work_mode: Mapped[str] = mapped_column(String, default=WorkMode.NOT_DISCUSSED, server_default=WorkMode.NOT_DISCUSSED)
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

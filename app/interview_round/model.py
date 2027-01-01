from datetime import date, time
from typing import Literal, get_args

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, one_of, text_column

RoundType = Literal[
    "HR screen",
    "Online assessment / coding",
    "Technical",
    "System design",
    "Managerial",
    "HR final",
]
Result = Literal["Scheduled", "Awaiting result", "Cleared", "Not cleared"]

ROUND_TYPES = get_args(RoundType)
RESULTS = get_args(Result)


class InterviewRound(Base):
    __tablename__ = "interview_round"
    __table_args__ = (
        one_of("round_type", ROUND_TYPES, "interview_round_type"),
        one_of("result", RESULTS, "interview_round_result"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("company.id", ondelete="CASCADE"), index=True)
    round_type: Mapped[str] = mapped_column(String, default="HR screen", server_default="HR screen")
    result: Mapped[str] = mapped_column(String, default="Scheduled", server_default="Scheduled")
    round_date: Mapped[date | None]
    round_time: Mapped[time | None]
    interviewer: Mapped[str] = text_column()
    venue: Mapped[str] = text_column()
    questions_asked: Mapped[str] = text_column(Text)
    feedback: Mapped[str] = text_column(Text)
    topics_to_revise: Mapped[str] = text_column(Text)

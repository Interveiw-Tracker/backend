from datetime import date, time

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, one_of

ROUND_TYPES = (
    "HR screen",
    "Online assessment / coding",
    "Technical",
    "System design",
    "Managerial",
    "HR final",
)
RESULTS = ("Scheduled", "Awaiting result", "Cleared", "Not cleared")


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
    interviewer: Mapped[str] = mapped_column(String, default="", server_default="")
    venue: Mapped[str] = mapped_column(String, default="", server_default="")
    questions_asked: Mapped[str] = mapped_column(Text, default="", server_default="")
    feedback: Mapped[str] = mapped_column(Text, default="", server_default="")
    topics_to_revise: Mapped[str] = mapped_column(Text, default="", server_default="")

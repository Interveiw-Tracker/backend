from datetime import date, time
from enum import StrEnum

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, one_of, text_column


class RoundType(StrEnum):
    HR_SCREEN = "HR screen"
    ONLINE_ASSESSMENT_CODING = "Online assessment / coding"
    TECHNICAL = "Technical"
    SYSTEM_DESIGN = "System design"
    MANAGERIAL = "Managerial"
    HR_FINAL = "HR final"


class Result(StrEnum):
    SCHEDULED = "Scheduled"
    POSITIVE = "Positive"
    HOLD = "Hold"
    NEGATIVE = "Negative"


class InterviewRound(Base):
    __tablename__ = "interview_rounds"
    __table_args__ = (
        one_of("round_type", RoundType, "interview_rounds_type"),
        one_of("result", Result, "interview_rounds_result"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)
    round_type: Mapped[str] = mapped_column(String, default=RoundType.HR_SCREEN, server_default=RoundType.HR_SCREEN)
    result: Mapped[str] = mapped_column(String, default=Result.SCHEDULED, server_default=Result.SCHEDULED)
    round_date: Mapped[date | None]
    round_time: Mapped[time | None]
    interviewer: Mapped[str] = text_column()
    venue: Mapped[str] = text_column()
    questions_asked: Mapped[str] = text_column(Text)
    feedback: Mapped[str] = text_column(Text)
    topics_to_revise: Mapped[str] = text_column(Text)

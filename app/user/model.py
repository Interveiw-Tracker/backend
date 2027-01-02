from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, text_column


class User(Base):
    # "user" is a reserved word in PostgreSQL.
    __tablename__ = "app_user"
    __table_args__ = (
        CheckConstraint("btrim(first_name) <> ''", name="app_user_first_name_not_blank"),
        CheckConstraint("experience_years >= 0", name="app_user_experience_years_not_negative"),
        CheckConstraint("current_ctc >= 0", name="app_user_current_ctc_not_negative"),
        CheckConstraint("expected_ctc >= 0", name="app_user_expected_ctc_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True)
    password_hash: Mapped[str] = mapped_column(String)
    first_name: Mapped[str] = mapped_column(String)
    last_name: Mapped[str] = text_column()
    phone: Mapped[str] = text_column()
    # The current role. "current_role" is a reserved word in PostgreSQL.
    job_title: Mapped[str] = text_column()
    current_company: Mapped[str] = text_column()
    experience_years: Mapped[float | None] = mapped_column(Numeric(4, 1, asdecimal=False))
    current_ctc: Mapped[float | None] = mapped_column(Numeric(6, 2, asdecimal=False))
    expected_ctc: Mapped[float | None] = mapped_column(Numeric(6, 2, asdecimal=False))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_login_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class RefreshToken(Base):
    __tablename__ = "refresh_token"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

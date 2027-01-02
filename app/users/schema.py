from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints

from app.core.schema import Lpa


Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Trimmed = Annotated[str, StringConstraints(strip_whitespace=True)]
Email = Annotated[EmailStr, StringConstraints(strip_whitespace=True, to_lower=True)]


class Register(BaseModel):
    first_name: Name
    last_name: Trimmed = ""
    email: Email
    password: Annotated[str, StringConstraints(min_length=8)]
    phone: Trimmed = ""
    current_role: Trimmed = ""
    current_company: Trimmed = ""
    experience_years: Annotated[float, Field(ge=0, le=100)] | None = None
    current_ctc: Lpa | None = None
    expected_ctc: Lpa | None = None


class Login(BaseModel):
    # Not validated as an address: a mistyped one is simply a wrong email.
    email: Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True)]
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class Tokens(BaseModel):
    access_token: str
    refresh_token: str


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    email: str
    first_name: str
    last_name: str
    phone: str
    current_role: str = Field(validation_alias="job_title")
    current_company: str
    experience_years: float | None
    current_ctc: float | None
    expected_ctc: float | None
    created_at: datetime
    last_login_at: datetime

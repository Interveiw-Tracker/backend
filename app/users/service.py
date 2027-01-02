import asyncio
import hashlib
import secrets
from datetime import UTC, datetime, timedelta

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.companies import service as companies_service
from app.core.auth import create_access_token
from app.users import repository
from app.users.model import RefreshToken, User
from app.users.schema import Login, Register, Tokens

REFRESH_LIFETIME = timedelta(days=30)

hasher = PasswordHasher()
# Checked when no User has the email, so that the refusal takes as long as a wrong password.
NOBODY_HASH = hasher.hash(secrets.token_urlsafe(32))


class EmailTaken(Exception):
    pass


class WrongCredentials(Exception):
    pass


class RefreshRefused(Exception):
    pass


class UserNotFound(Exception):
    pass


async def _hash_token(token: str) -> str:
    # The token is long and random, so a fast hash is enough.
    return hashlib.sha256(token.encode()).hexdigest()


async def _issue_tokens(session: AsyncSession, user_id: int) -> Tokens:
    """A new pair for a User. The caller commits."""
    refresh_token = secrets.token_urlsafe(32)
    record = RefreshToken(
        user_id=user_id,
        token_hash=await _hash_token(refresh_token),
        expires_at=datetime.now(UTC) + REFRESH_LIFETIME,
    )
    await repository.add_refresh_token(session, record)
    return Tokens(access_token=await create_access_token(user_id), refresh_token=refresh_token)


async def register(session: AsyncSession, data: Register) -> Tokens:
    # Hashing is slow on purpose, so it runs off the event loop.
    password_hash = await asyncio.to_thread(hasher.hash, data.password)
    now = datetime.now(UTC)
    fields = data.model_dump(exclude={"password", "current_role"})
    user = User(
        **fields, job_title=data.current_role, password_hash=password_hash, created_at=now, last_login_at=now
    )
    try:
        await repository.add(session, user)
    except IntegrityError:
        raise EmailTaken
    # Companies saved before there was a login go to the first User, as there are none left for a later one.
    await companies_service.claim_ownerless(session, user.id)
    tokens = await _issue_tokens(session, user.id)
    await session.commit()
    return tokens


async def login(session: AsyncSession, data: Login) -> Tokens:
    user = await repository.get_by_email(session, data.email)
    password_hash = user.password_hash if user else NOBODY_HASH
    try:
        await asyncio.to_thread(hasher.verify, password_hash, data.password)
    except VerifyMismatchError:
        raise WrongCredentials
    if user is None:
        raise WrongCredentials
    await repository.set_last_login(user, datetime.now(UTC))
    tokens = await _issue_tokens(session, user.id)
    await session.commit()
    return tokens


async def refresh(session: AsyncSession, refresh_token: str) -> Tokens:
    """Exchange a refresh token for a new pair, retiring the one sent."""
    record = await repository.take_refresh_token(session, await _hash_token(refresh_token))
    if record is None or record.expires_at <= datetime.now(UTC):
        # An expired token is of no further use, so its removal is kept.
        await session.commit()
        raise RefreshRefused
    tokens = await _issue_tokens(session, record.user_id)
    await session.commit()
    return tokens


async def logout(session: AsyncSession, refresh_token: str) -> None:
    await repository.take_refresh_token(session, await _hash_token(refresh_token))
    await session.commit()


async def get_user(session: AsyncSession, user_id: int) -> User:
    user = await repository.get(session, user_id)
    if user is None:
        raise UserNotFound
    return user

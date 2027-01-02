from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.users.model import RefreshToken, User


async def add(session: AsyncSession, user: User) -> None:
    session.add(user)
    # Gives the User an id, and fails here if the email is taken.
    await session.flush()


async def get(session: AsyncSession, user_id: int) -> User | None:
    return await session.get(User, user_id)


async def get_by_email(session: AsyncSession, email: str) -> User | None:
    return (await session.execute(select(User).where(User.email == email))).scalar_one_or_none()


async def set_last_login(user: User, when: datetime) -> None:
    user.last_login_at = when


async def take_refresh_token(session: AsyncSession, token_hash: str) -> RefreshToken | None:
    """Delete a token and return it. Of two requests sending the same one, only one gets it."""
    statement = delete(RefreshToken).where(RefreshToken.token_hash == token_hash).returning(RefreshToken)
    return (await session.execute(statement)).scalar_one_or_none()


async def add_refresh_token(session: AsyncSession, token: RefreshToken) -> None:
    session.add(token)

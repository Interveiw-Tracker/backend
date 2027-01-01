import asyncio
import os
import sys
from datetime import date

from app.core.config import settings

# Everything, including the migrations, must use the test database.
assert settings.test_database_url, "TEST_DATABASE_URL is not set"
os.environ["DATABASE_URL"] = settings.database_url = settings.test_database_url

import pytest_asyncio  # noqa: E402
from httpx import ASGITransport, AsyncClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.company.model import Company  # noqa: E402
from app.core.database import engine, session_factory  # noqa: E402
from app.interview_round.model import InterviewRound  # noqa: E402
from app.main import app  # noqa: E402


@pytest_asyncio.fixture(autouse=True)
async def fresh_database():
    """Every test starts from a freshly set up database."""
    async with engine.begin() as connection:
        await connection.execute(text("DROP SCHEMA public CASCADE"))
        await connection.execute(text("CREATE SCHEMA public"))
    migrate = await asyncio.create_subprocess_exec(sys.executable, "-m", "alembic", "upgrade", "head")
    assert await migrate.wait() == 0, "migrations failed"
    yield
    await engine.dispose()


@pytest_asyncio.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        yield http


@pytest_asyncio.fixture
async def two_companies():
    """Added directly because there is no create endpoint yet."""
    acme = Company(
        name="Acme",
        status="In process",
        offered_ctc=11.8,
        rounds=[
            InterviewRound(round_type="HR screen", round_date=date(2030, 1, 10)),
            InterviewRound(round_type="Technical", round_date=date(2030, 1, 15)),
        ],
    )
    async with session_factory() as session:
        session.add(acme)
        await session.commit()
        session.add(Company(name="Globex"))
        await session.commit()

import asyncio
import os
import sys

from app.core.config import settings

# Everything, including the migrations, must use the test database.
assert settings.test_database_url, "TEST_DATABASE_URL is not set"
os.environ["DATABASE_URL"] = settings.database_url = settings.test_database_url

import pytest_asyncio  # noqa: E402
from httpx import ASGITransport, AsyncClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.company.model import Company  # noqa: E402
from app.core.database import engine, session_factory  # noqa: E402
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
async def own_company():
    """A Company of the user's own. Added directly because there is no create endpoint yet."""
    async with session_factory() as session:
        session.add(Company(name="Acme"))
        await session.commit()

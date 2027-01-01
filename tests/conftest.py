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

from app.core.database import engine  # noqa: E402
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
async def two_companies(client):
    rounds = [
        {"round_type": "HR screen", "round_date": "2030-01-10"},
        {"round_type": "Technical", "round_date": "2030-01-15"},
    ]
    acme = {"name": "Acme", "status": "In process", "offered_ctc": 11.8, "rounds": rounds}
    for body in (acme, {"name": "Globex"}):
        assert (await client.post("/api/companies", json=body)).status_code == 201

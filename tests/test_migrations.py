import asyncio
import sys

from sqlalchemy import text

from app.core.database import engine


async def alembic(*args):
    process = await asyncio.create_subprocess_exec(sys.executable, "-m", "alembic", *args)
    assert await process.wait() == 0, "migration failed"


async def test_call_received_is_split_by_how_the_recruiter_got_in_touch():
    await alembic("downgrade", "0001")
    async with engine.begin() as connection:
        await connection.execute(
            text("INSERT INTO company (name, contacted_via) VALUES ('Acme', 'Phone call'), ('Globex', 'LinkedIn')")
        )

    await alembic("upgrade", "head")

    async with engine.connect() as connection:
        rows = (await connection.execute(text("SELECT status, work_mode FROM company ORDER BY name"))).all()
    # The work mode was already recorded, so it is kept.
    assert [tuple(row) for row in rows] == [("Received Phone call", "Hybrid"), ("Reached out", "Hybrid")]

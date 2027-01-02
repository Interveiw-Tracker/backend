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
        rows = (await connection.execute(text("SELECT status, work_mode FROM companies ORDER BY name"))).all()
    # The work mode was already recorded, so it is kept.
    assert [tuple(row) for row in rows] == [("Received Phone call", "Hybrid"), ("Reached out", "Hybrid")]


async def test_round_results_become_positive_hold_and_negative():
    await alembic("downgrade", "0002")
    async with engine.begin() as connection:
        await connection.execute(text("INSERT INTO company (id, name) VALUES (1, 'Acme')"))
        await connection.execute(
            text(
                "INSERT INTO interview_round (company_id, result) "
                "VALUES (1, 'Cleared'), (1, 'Awaiting result'), (1, 'Not cleared'), (1, 'Scheduled')"
            )
        )

    await alembic("upgrade", "head")

    async with engine.connect() as connection:
        results = (await connection.execute(text("SELECT result FROM interview_rounds ORDER BY id"))).scalars().all()
    assert results == ["Positive", "Hold", "Negative", "Scheduled"]

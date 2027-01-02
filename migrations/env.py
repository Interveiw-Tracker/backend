import asyncio

from alembic import context
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

from app.company import model as company_model  # noqa: F401
from app.core.config import settings
from app.core.database import Base
from app.interview_round import model as interview_round_model  # noqa: F401
from app.user import model as user_model  # noqa: F401


def migrate(connection: Connection) -> None:
    # Alembic's migration context is synchronous; it runs inside run_sync.
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


async def main() -> None:
    engine = create_async_engine(settings.database_url)
    async with engine.connect() as connection:
        await connection.run_sync(migrate)
    await engine.dispose()


asyncio.run(main())

from sqlalchemy import update

from app.company.model import Company
from app.core.database import session_factory


async def names(client) -> list[str]:
    return [company["name"] for company in (await client.get("/api/companies")).json()]


async def test_removing_samples_keeps_my_own_companies(client, own_company):
    response = await client.delete("/api/samples")

    assert response.status_code == 204
    assert await names(client) == ["Acme"]


async def test_removing_samples_when_none_are_left_still_succeeds(client):
    await client.delete("/api/samples")

    response = await client.delete("/api/samples")

    assert response.status_code == 204
    assert await names(client) == []


async def test_an_edited_sample_is_removed_too(client):
    # Edited directly because there is no update endpoint yet.
    async with session_factory() as session:
        await session.execute(update(Company).where(Company.name == "Sample Labs").values(name="Renamed by me"))
        await session.commit()

    await client.delete("/api/samples")

    assert await names(client) == []

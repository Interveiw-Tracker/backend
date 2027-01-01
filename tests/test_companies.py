from datetime import date, timedelta


def days_from_today(offset: int) -> str:
    return (date.today() + timedelta(days=offset)).isoformat()


async def test_a_fresh_database_lists_the_five_samples(client):
    response = await client.get("/api/companies")

    assert response.status_code == 200
    assert [(c["name"], c["role"], c["status"]) for c in response.json()] == [
        ("Sample Labs", "React developer", "In process"),
        ("Example Soft", "Frontend engineer", "Awaiting response"),
        ("Demo Systems", "UI developer", "Offer"),
        ("Placeholder Tech", "Full stack developer", "Rejected"),
        ("Mock Digital", "Software engineer", "Call received"),
    ]


async def sample(client, name: str) -> dict:
    companies = (await client.get("/api/companies")).json()
    return next(c for c in companies if c["name"] == name)


async def test_samples_carry_their_rounds_with_dates_relative_to_setup(client):
    labs = await sample(client, "Sample Labs")

    assert [(r["round_type"], r["result"], r["round_date"]) for r in labs["rounds"]] == [
        ("HR screen", "Cleared", days_from_today(-2)),
        ("Technical", "Scheduled", days_from_today(2)),
    ]
    assert labs["tentative_date"] == days_from_today(2)
    assert labs["contacted_on"] == days_from_today(-3)
    assert labs["is_sample"] is True


async def test_one_company_can_be_read_with_its_rounds(client):
    listed = await sample(client, "Demo Systems")

    response = await client.get(f"/api/companies/{listed['id']}")

    assert response.status_code == 200
    body = response.json()
    assert (body["name"], body["recruiter_name"], body["offered_ctc"]) == ("Demo Systems", "Neha (sample)", 11.8)
    assert [r["round_type"] for r in body["rounds"]] == ["HR final"]


async def test_reading_an_unknown_company_is_not_found(client):
    response = await client.get("/api/companies/999999")

    assert response.status_code == 404

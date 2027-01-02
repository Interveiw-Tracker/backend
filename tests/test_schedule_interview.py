import pytest


async def create(client, **fields):
    return (await client.post("/api/companies", json={"name": "Acme", **fields})).json()


async def read(client, company_id):
    return (await client.get(f"/api/companies/{company_id}")).json()


async def schedule(client, company_id, **fields):
    return await client.post(f"/api/companies/{company_id}/rounds", json={"round_date": "2030-01-10", **fields})


async def test_a_round_is_saved_as_scheduled_unless_a_result_is_given(client):
    company = await create(client)

    response = await schedule(
        client, company["id"], round_type="Technical", round_time="10:30:00", interviewer="Lee", venue="Meet",
    )

    assert response.status_code == 201
    [saved] = (await read(client, company["id"]))["rounds"]
    assert saved == response.json()
    assert [saved[k] for k in ("round_type", "result", "round_date", "round_time", "interviewer", "venue")] == [
        "Technical", "Scheduled", "2030-01-10", "10:30:00", "Lee", "Meet",
    ]


async def test_a_round_that_already_happened_keeps_its_result_and_notes(client):
    company = await create(client)
    notes = {"result": "Positive", "questions_asked": "Q", "feedback": "Positive", "topics_to_revise": "T"}

    await schedule(client, company["id"], **notes)

    [saved] = (await read(client, company["id"]))["rounds"]
    assert {key: saved[key] for key in notes} == notes


async def test_the_round_is_an_hr_screen_unless_another_type_is_chosen(client):
    company = await create(client)

    response = await schedule(client, company["id"])

    assert response.json()["round_type"] == "HR screen"


@pytest.mark.parametrize(
    "before, after",
    [
        ("Received Phone call", "In process"),
        ("Reached out", "In process"),
        ("Awaiting response", "In process"),
        ("No response", "In process"),
        ("In process", "In process"),
        ("Offer", "Offer"),
        ("Rejected", "Rejected"),
        ("Declined", "Declined"),
    ],
)
async def test_scheduling_moves_the_status_and_clears_will_get_back(client, before, after):
    company = await create(client, status=before, will_get_back=True)

    await schedule(client, company["id"])

    saved = await read(client, company["id"])
    assert (saved["status"], saved["will_get_back"]) == (after, False)


@pytest.mark.parametrize("body", [{}, {"round_date": None}, {"round_date": "soon"}, {"round_date": "2030-01-10", "round_type": "Chat"}])
async def test_a_round_without_a_valid_date_or_type_is_rejected(client, body):
    company = await create(client, will_get_back=True)

    response = await client.post(f"/api/companies/{company['id']}/rounds", json=body)

    assert response.status_code == 422
    assert await read(client, company["id"]) == company


async def test_scheduling_for_an_unknown_company_is_not_found(client):
    response = await schedule(client, 999999)

    assert response.status_code == 404

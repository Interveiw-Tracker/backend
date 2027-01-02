import pytest


@pytest.fixture
async def acme(client):
    body = {"name": "Acme", "role": "React developer", "current_ctc": 8, "rounds": [{"venue": "Meet"}, {}]}
    return (await client.post("/api/companies", json=body)).json()


async def read(client, company_id):
    return (await client.get(f"/api/companies/{company_id}")).json()


async def test_only_the_fields_sent_are_changed(client, acme):
    response = await client.patch(f"/api/companies/{acme['id']}", json={"status": "Offer", "current_ctc": None})

    assert response.status_code == 200
    assert await read(client, acme["id"]) == {**acme, "status": "Offer", "current_ctc": None}


@pytest.mark.parametrize(
    "changes",
    [
        {"name": ""},
        {"name": "  "},
        {"name": None},
        {"role": None},
        {"status": "Hired"},
        {"status": None},
        {"will_get_back": None},
        {"contacted_on": "soon"},
        {"expected_ctc": 10000},
    ],
)
async def test_an_invalid_change_is_rejected_and_nothing_changes(client, acme, changes):
    response = await client.patch(f"/api/companies/{acme['id']}", json=changes)

    assert response.status_code == 422
    assert await read(client, acme["id"]) == acme


async def test_only_the_round_fields_sent_are_changed(client, acme):
    first, second = acme["rounds"]

    response = await client.patch(f"/api/rounds/{first['id']}", json={"result": "Positive", "round_date": "2030-01-10"})

    assert response.status_code == 200
    assert (await read(client, acme["id"]))["rounds"] == [
        {**first, "result": "Positive", "round_date": "2030-01-10"},
        second,
    ]


@pytest.mark.parametrize(
    "changes", [{"result": "Passed"}, {"round_type": None}, {"feedback": None}, {"round_time": "noon"}]
)
async def test_an_invalid_round_change_is_rejected(client, acme, changes):
    response = await client.patch(f"/api/rounds/{acme['rounds'][0]['id']}", json=changes)

    assert response.status_code == 422
    assert await read(client, acme["id"]) == acme


async def test_deleting_a_company_removes_it_and_its_rounds(client, acme):
    response = await client.delete(f"/api/companies/{acme['id']}")

    assert response.status_code == 204
    assert (await client.get("/api/companies")).json() == []
    assert (await client.patch(f"/api/rounds/{acme['rounds'][0]['id']}", json={})).status_code == 404


@pytest.mark.parametrize(
    "method, path", [("PATCH", "/api/companies/999999"), ("DELETE", "/api/companies/999999"), ("PATCH", "/api/rounds/999999")]
)
async def test_an_unknown_company_or_round_is_not_found(client, method, path):
    response = await client.request(method, path, json={})

    assert response.status_code == 404

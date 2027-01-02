async def read(client, company_id):
    return (await client.get(f"/api/companies/{company_id}")).json()


async def test_deleting_a_round_leaves_the_others_and_the_company_as_it_was(client, two_companies):
    acme = (await client.get("/api/companies")).json()[-1]
    first, second = acme["rounds"]

    response = await client.delete(f"/api/rounds/{first['id']}")

    assert response.status_code == 204
    assert await read(client, acme["id"]) == {**acme, "rounds": [second]}


async def test_deleting_an_unknown_round_is_not_found(client):
    assert (await client.delete("/api/rounds/999999")).status_code == 404

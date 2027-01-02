async def test_a_fresh_database_has_no_companies(client):
    response = await client.get("/api/companies")

    assert response.status_code == 200
    assert response.json() == []


async def test_companies_are_listed_newest_first(client, two_companies):
    companies = (await client.get("/api/companies")).json()

    assert [(c["name"], c["status"]) for c in companies] == [
        ("Globex", "Received Phone call"),
        ("Acme", "In process"),
    ]


async def test_one_company_can_be_read_with_its_rounds(client, two_companies):
    listed = (await client.get("/api/companies")).json()[1]

    response = await client.get(f"/api/companies/{listed['id']}")

    assert response.status_code == 200
    body = response.json()
    assert (body["name"], body["offered_ctc"]) == ("Acme", 11.8)
    assert [(r["round_type"], r["round_date"]) for r in body["rounds"]] == [
        ("HR screen", "2030-01-10"),
        ("Technical", "2030-01-15"),
    ]


async def test_reading_an_unknown_company_is_not_found(client):
    response = await client.get("/api/companies/999999")

    assert response.status_code == 404

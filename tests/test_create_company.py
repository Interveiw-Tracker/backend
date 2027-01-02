import pytest


async def test_a_logged_company_can_be_read_back_with_the_default_choices(client):
    response = await client.post("/api/companies", json={"name": "Acme"})

    assert response.status_code == 201
    saved = (await client.get(f"/api/companies/{response.json()['id']}")).json()
    assert (saved["name"], saved["status"], saved["contacted_via"], saved["source"], saved["work_mode"]) == (
        "Acme", "Received Phone call", "Phone call", "Naukri", "Not discussed",
    )
    assert saved["rounds"] == []


@pytest.mark.parametrize("channel", ["Email", "LinkedIn", "Naukri", "WhatsApp", "Other"])
async def test_a_company_that_did_not_phone_has_reached_out(client, channel):
    response = await client.post("/api/companies", json={"name": "Acme", "contacted_via": channel})

    assert response.json()["status"] == "Reached out"


async def test_a_chosen_status_is_kept_whatever_the_channel(client):
    body = {"name": "Acme", "contacted_via": "LinkedIn", "status": "Received Phone call"}

    response = await client.post("/api/companies", json=body)

    assert response.json()["status"] == "Received Phone call"


async def test_every_field_and_round_is_saved_and_the_status_is_left_alone(client):
    details = {
        "name": "Acme", "role": "React developer", "status": "Received Phone call", "location": "Pune",
        "work_mode": "Remote", "recruiter_name": "Dana", "contacted_via": "WhatsApp", "phone": "98765",
        "email": "dana@example.com", "source": "Referral", "contacted_on": "2030-01-02",
        "salary_discussed": "12-14 LPA", "current_ctc": 8, "expected_ctc": 12.5, "offered_ctc": 13,
        "tentative_date": "2030-01-09", "will_get_back": True, "next_action": "Send resume",
        "discussion_notes": "Two rounds", "jd_text": "Build things", "jd_link": "https://example.com/jd",
    }
    rounds = [
        {"round_type": "Technical", "result": "Scheduled", "round_date": "2030-01-10", "round_time": "10:30:00",
         "interviewer": "Lee", "venue": "Meet", "questions_asked": "Q", "feedback": "F", "topics_to_revise": "T"},
        {"round_type": "HR final", "result": "Positive"},
    ]

    created = await client.post("/api/companies", json={**details, "rounds": rounds})

    saved = (await client.get(f"/api/companies/{created.json()['id']}")).json()
    assert {key: saved[key] for key in details} == details
    assert [r["round_type"] for r in saved["rounds"]] == ["Technical", "HR final"]
    assert {key: saved["rounds"][0][key] for key in rounds[0]} == rounds[0]


async def test_the_same_company_name_can_be_saved_twice(client):
    await client.post("/api/companies", json={"name": "Acme"})
    await client.post("/api/companies", json={"name": "Acme"})

    names = [c["name"] for c in (await client.get("/api/companies")).json()]

    assert names == ["Acme", "Acme"]


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"name": ""},
        {"name": "   "},
        {"name": "Acme", "status": "Hired"},
        {"name": "Acme", "work_mode": "Office"},
        {"name": "Acme", "contacted_via": "Fax"},
        {"name": "Acme", "source": "Friend"},
        {"name": "Acme", "contacted_on": "yesterday"},
        {"name": "Acme", "current_ctc": -1},
        {"name": "Acme", "offered_ctc": 10000},
        {"name": "Acme", "offered_ctc": 9999.999},
        {"name": "Acme", "rounds": [{"round_type": "Chat"}]},
        {"name": "Acme", "rounds": [{"result": "Passed"}]},
    ],
)
async def test_invalid_input_is_rejected_and_nothing_is_saved(client, body):
    response = await client.post("/api/companies", json=body)

    assert response.status_code == 422
    assert (await client.get("/api/companies")).json() == []


async def test_a_round_and_the_follow_up_fields_have_defaults(client):
    created = await client.post("/api/companies", json={"name": "Acme", "rounds": [{}]})

    saved = (await client.get(f"/api/companies/{created.json()['id']}")).json()
    assert (saved["will_get_back"], saved["contacted_on"], saved["tentative_date"]) == (False, None, None)
    assert [(r["round_type"], r["result"], r["round_date"]) for r in saved["rounds"]] == [("HR screen", "Scheduled", None)]

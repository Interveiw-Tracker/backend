import pytest

SIGN_UP = {"first_name": "Asha", "last_name": "Rao", "email": "asha@example.com", "password": "password123"}


async def test_signing_up_gives_tokens_that_identify_the_user(anonymous):
    response = await anonymous.post("/api/auth/register", json={**SIGN_UP, "email": " Asha@Example.com "})

    assert response.status_code == 201
    tokens = response.json()
    assert tokens["refresh_token"]

    me = await anonymous.get("/api/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"})

    assert me.status_code == 200
    user = me.json()
    assert (user["email"], user["first_name"], user["last_name"]) == ("asha@example.com", "Asha", "Rao")
    assert user["created_at"] and user["last_login_at"] == user["created_at"]


async def test_an_email_can_be_registered_once_whatever_its_capitals(anonymous):
    await anonymous.post("/api/auth/register", json=SIGN_UP)

    response = await anonymous.post("/api/auth/register", json={**SIGN_UP, "email": "ASHA@example.com"})

    assert response.status_code == 409


@pytest.mark.parametrize(
    "changes",
    [{"first_name": ""}, {"first_name": "  "}, {"first_name": None}, {"email": "asha@example"}, {"password": "seven77"}],
)
async def test_invalid_sign_up_details_are_rejected(anonymous, changes):
    response = await anonymous.post("/api/auth/register", json={**SIGN_UP, **changes})

    assert response.status_code == 422


PROFILE = {
    "phone": "98765 43210",
    "current_role": "Developer",
    "current_company": "Initech",
    "experience_years": 4.5,
    "current_ctc": 12,
    "expected_ctc": 18.5,
}


async def profile(http, **extra):
    tokens = (await http.post("/api/auth/register", json={**SIGN_UP, **extra})).json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    user = (await http.get("/api/auth/me", headers=headers)).json()
    return {key: user[key] for key in PROFILE}


async def test_profile_details_are_saved_with_the_user(anonymous):
    assert await profile(anonymous, **PROFILE) == PROFILE


async def test_profile_details_can_all_be_left_out(anonymous):
    assert await profile(anonymous) == {
        "phone": "",
        "current_role": "",
        "current_company": "",
        "experience_years": None,
        "current_ctc": None,
        "expected_ctc": None,
    }


@pytest.mark.parametrize("field", ["experience_years", "current_ctc", "expected_ctc"])
async def test_a_negative_number_is_rejected(anonymous, field):
    response = await anonymous.post("/api/auth/register", json={**SIGN_UP, field: -1})

    assert response.status_code == 422

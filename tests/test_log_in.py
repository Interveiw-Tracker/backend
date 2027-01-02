import pytest

from tests.conftest import bearer, sign_up


async def log_in(http, email="asha@example.com", password="password123"):
    return await http.post("/api/auth/login", json={"email": email, "password": password})


async def me(http, tokens):
    return (await http.get("/api/auth/me", headers=bearer(tokens))).json()


async def test_logging_in_reaches_the_same_companies(client, anonymous):
    await client.post("/api/companies", json={"name": "Acme"})

    response = await log_in(anonymous, " ASHA@example.com ")

    assert response.status_code == 200
    tokens = response.json()
    assert tokens["refresh_token"]
    headers = bearer(tokens)
    assert [c["name"] for c in (await anonymous.get("/api/companies", headers=headers)).json()] == ["Acme"]


async def test_logging_in_records_when(anonymous):
    await sign_up(anonymous, "asha@example.com")

    user = await me(anonymous, (await log_in(anonymous)).json())

    assert user["last_login_at"] > user["created_at"]


@pytest.mark.parametrize(
    "email, password",
    [("asha@example.com", "password124"), ("ben@example.com", "password123"), ("not an email", "password123")],
)
async def test_a_wrong_email_or_password_gets_the_same_refusal(client, anonymous, email, password):
    response = await log_in(anonymous, email, password)

    assert response.status_code == 401
    assert response.json() == {"detail": "Wrong email or password"}

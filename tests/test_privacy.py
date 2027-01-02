import base64
import json
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from sqlalchemy import text

from app.core.config import settings
from app.core.database import engine
from tests.conftest import sign_up

REQUESTS = [
    ("GET", "/api/companies"),
    ("GET", "/api/companies/{company}"),
    ("POST", "/api/companies"),
    ("PATCH", "/api/companies/{company}"),
    ("DELETE", "/api/companies/{company}"),
    ("POST", "/api/companies/{company}/rounds"),
    ("PATCH", "/api/rounds/{round}"),
    ("DELETE", "/api/rounds/{round}"),
    ("GET", "/api/auth/me"),
]
BODY = {"name": "Mine now", "round_date": "2030-01-10", "user_id": 2}


@pytest.fixture
async def acme(client):
    return (await client.post("/api/companies", json={"name": "Acme", "rounds": [{}]})).json()


def fill(path, company):
    return path.format(company=company["id"], round=company["rounds"][0]["id"])


def token(secret=None, **claims):
    claims = {"sub": "1", "exp": datetime.now(UTC) + timedelta(minutes=5), **claims}
    return jwt.encode(claims, secret or settings.jwt_secret, algorithm="HS256")


def unsigned():
    parts = [{"alg": "none"}, {"sub": "1", "exp": 4102444800}]
    return ".".join(base64.urlsafe_b64encode(json.dumps(p).encode()).decode().rstrip("=") for p in parts) + "."


BAD_HEADERS = {
    "missing": lambda: {},
    "garbage": lambda: {"Authorization": "Bearer nonsense"},
    "expired": lambda: {"Authorization": f"Bearer {token(exp=datetime.now(UTC) - timedelta(seconds=1))}"},
    "wrong secret": lambda: {"Authorization": f"Bearer {token(secret='x' * 40)}"},
    "unsigned": lambda: {"Authorization": f"Bearer {unsigned()}"},
}


@pytest.mark.parametrize("method, path", REQUESTS)
@pytest.mark.parametrize("header", BAD_HEADERS)
async def test_a_request_without_a_valid_access_token_is_refused(client, anonymous, acme, method, path, header):
    response = await anonymous.request(method, fill(path, acme), json=BODY, headers=BAD_HEADERS[header]())

    assert response.status_code == 401
    assert (await client.get("/api/companies")).json() == [acme]


@pytest.mark.parametrize("method, path", [r for r in REQUESTS if "{" in r[1]])
async def test_another_users_record_is_not_found(client, other, acme, method, path):
    response = await other.request(method, fill(path, acme), json=BODY)

    assert response.status_code == 404
    assert (await client.get("/api/companies")).json() == [acme]


async def test_each_user_lists_only_their_own_companies(client, other, acme):
    assert (await other.get("/api/companies")).json() == []

    await other.post("/api/companies", json={"name": "Acme", "user_id": 1})

    assert (await client.get("/api/companies")).json() == [acme]
    assert len((await other.get("/api/companies")).json()) == 1


async def test_companies_saved_before_there_was_a_login_go_to_the_first_user_only(anonymous):
    # The API cannot create a Company without an owner, so this one step writes to the database.
    async with engine.begin() as connection:
        await connection.execute(text("INSERT INTO companies (name) VALUES ('Acme'), ('Globex')"))
        await connection.execute(
            text("INSERT INTO interview_rounds (company_id) SELECT id FROM companies WHERE name = 'Acme'")
        )

    await sign_up(anonymous, "first@example.com")
    first = (await anonymous.get("/api/companies")).json()
    await sign_up(anonymous, "second@example.com")
    second = (await anonymous.get("/api/companies")).json()

    assert [(c["name"], len(c["rounds"])) for c in first] == [("Globex", 0), ("Acme", 1)]
    assert second == []

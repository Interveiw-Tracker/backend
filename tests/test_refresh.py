import asyncio
from datetime import timedelta

from app.users import service
from tests.conftest import bearer, register



async def refresh(http, token):
    return await http.post("/api/auth/refresh", json={"refresh_token": token})


async def me(http, access_token):
    return await http.get("/api/auth/me", headers=bearer({"access_token": access_token}))


async def test_a_refresh_token_is_exchanged_for_a_new_pair(anonymous):
    tokens = await register(anonymous)
    before = (await me(anonymous, tokens["access_token"])).json()

    response = await refresh(anonymous, tokens["refresh_token"])

    assert response.status_code == 200
    new = response.json()
    assert new["refresh_token"] != tokens["refresh_token"]
    # Refreshing is not logging in.
    assert (await me(anonymous, new["access_token"])).json() == before
    assert (await refresh(anonymous, new["refresh_token"])).status_code == 200


async def test_a_used_or_unknown_refresh_token_is_refused(anonymous):
    tokens = await register(anonymous)
    await refresh(anonymous, tokens["refresh_token"])

    for token in (tokens["refresh_token"], "nonsense"):
        assert (await refresh(anonymous, token)).status_code == 401


async def test_one_refresh_token_cannot_be_used_twice_at_once(anonymous):
    token = (await register(anonymous))["refresh_token"]

    responses = await asyncio.gather(refresh(anonymous, token), refresh(anonymous, token))

    assert sorted(response.status_code for response in responses) == [200, 401]


async def test_an_expired_refresh_token_is_refused(anonymous, monkeypatch):
    # Issued already expired, rather than waiting 30 days.
    monkeypatch.setattr(service, "REFRESH_LIFETIME", timedelta(seconds=-1))
    tokens = await register(anonymous)

    assert (await refresh(anonymous, tokens["refresh_token"])).status_code == 401

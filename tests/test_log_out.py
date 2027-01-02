from tests.conftest import SIGN_UP, register

async def log_out(http, tokens):
    return await http.post("/api/auth/logout", json={"refresh_token": tokens["refresh_token"]})


async def refresh(http, tokens):
    return await http.post("/api/auth/refresh", json={"refresh_token": tokens["refresh_token"]})


async def test_logging_out_revokes_the_refresh_token(anonymous):
    tokens = await register(anonymous)

    assert (await log_out(anonymous, tokens)).status_code == 204
    assert (await refresh(anonymous, tokens)).status_code == 401
    # Nothing left to revoke is not an error.
    assert (await log_out(anonymous, tokens)).status_code == 204


async def test_another_device_stays_signed_in(anonymous):
    laptop = await register(anonymous)
    credentials = {"email": SIGN_UP["email"], "password": SIGN_UP["password"]}
    phone = (await anonymous.post("/api/auth/login", json=credentials)).json()

    await log_out(anonymous, laptop)

    assert (await refresh(anonymous, phone)).status_code == 200

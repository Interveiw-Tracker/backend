from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import settings

ACCESS_LIFETIME = timedelta(minutes=15)
ALGORITHM = "HS256"

bearer = HTTPBearer(auto_error=False)


async def create_access_token(user_id: int) -> str:
    claims = {"sub": str(user_id), "exp": datetime.now(UTC) + ACCESS_LIFETIME}
    return jwt.encode(claims, settings.jwt_secret, algorithm=ALGORITHM)


async def current_user_id(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> int:
    rejected = HTTPException(status_code=401, detail="Not signed in", headers={"WWW-Authenticate": "Bearer"})
    if credentials is None:
        raise rejected
    try:
        claims = jwt.decode(
            credentials.credentials,
            settings.jwt_secret,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
    except jwt.InvalidTokenError:
        raise rejected
    return int(claims["sub"])


CurrentUserId = Annotated[int, Depends(current_user_id)]

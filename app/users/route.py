from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import CurrentUserId
from app.core.database import get_session
from app.users import service
from app.users.model import User
from app.users.schema import Login, RefreshRequest, Register, Tokens, UserRead

router = APIRouter(prefix="/api/auth", tags=["auth"])

Session = Annotated[AsyncSession, Depends(get_session)]


@router.post("/register", response_model=Tokens, status_code=201)
async def register(data: Register, session: Session) -> Tokens:
    try:
        return await service.register(session, data)
    except service.EmailTaken:
        raise HTTPException(status_code=409, detail="That email is already registered")


@router.post("/login", response_model=Tokens)
async def login(data: Login, session: Session) -> Tokens:
    try:
        return await service.login(session, data)
    except service.WrongCredentials:
        raise HTTPException(status_code=401, detail="Wrong email or password")


@router.post("/refresh", response_model=Tokens)
async def refresh(data: RefreshRequest, session: Session) -> Tokens:
    try:
        return await service.refresh(session, data.refresh_token)
    except service.RefreshRefused:
        raise HTTPException(status_code=401, detail="Your session has ended")


@router.post("/logout", status_code=204)
async def logout(data: RefreshRequest, session: Session) -> None:
    await service.logout(session, data.refresh_token)


@router.get("/me", response_model=UserRead)
async def me(user_id: CurrentUserId, session: Session) -> User:
    try:
        return await service.get_user(session, user_id)
    except service.UserNotFound:
        raise HTTPException(status_code=401, detail="Not signed in")

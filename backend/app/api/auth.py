from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import security as security_utils
from app.auth import jwt as jwt_utils
from app.core.db_dependencies import get_db
from app.repositories.user_repositories import UserRepository
from app.repositories.token_repository import TokenRepository
from app.schemas.auth import (
    RegisterIn,
    LoginIn,
    TokenOut,
    RefreshIn,
    LogoutIn,
    UserOut,
)
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterIn, db: AsyncSession = Depends(get_db)):
    existing = await UserRepository.get_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    hashed = security_utils.hash_password(payload.password)
    user = await UserRepository.create(db, email=payload.email, username=payload.username, hashed_password=hashed)
    return user


@router.post("/login", response_model=TokenOut)
async def login(payload: LoginIn, db: AsyncSession = Depends(get_db)):
    user = await UserRepository.get_by_email(db, payload.email)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    if not security_utils.verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    access_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt_utils.create_access_token(user.id, expires_delta=access_expires)

    refresh_expires = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_token, jti, exp = jwt_utils.create_refresh_token(user.id, expires_delta=refresh_expires)

    await TokenRepository.create(db, jti=jti, user_id=user.id, expires_delta=refresh_expires)

    return TokenOut(access_token=access_token, refresh_token=refresh_token, expires_at=exp)


@router.post("/refresh", response_model=TokenOut)
async def refresh(payload: RefreshIn, db: AsyncSession = Depends(get_db)):
    try:
        data = jwt_utils.decode_token(payload.refresh_token)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    if data.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    jti = data.get("jti")
    user_id = data.get("sub")
    if not jti or not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")

    revoked = await TokenRepository.is_revoked(db, jti)
    if revoked:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token revoked or expired")

    # rotate: revoke old and create new
    await TokenRepository.revoke(db, jti)

    access_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt_utils.create_access_token(user_id, expires_delta=access_expires)

    refresh_expires = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    new_refresh_token, new_jti, new_exp = jwt_utils.create_refresh_token(user_id, expires_delta=refresh_expires)
    await TokenRepository.create(db, jti=new_jti, user_id=user_id, expires_delta=refresh_expires)

    return TokenOut(access_token=access_token, refresh_token=new_refresh_token, expires_at=new_exp)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(payload: LogoutIn, db: AsyncSession = Depends(get_db)):
    try:
        data = jwt_utils.decode_token(payload.refresh_token)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    if data.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    jti = data.get("jti")
    if not jti:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")

    await TokenRepository.revoke(db, jti)
    return None

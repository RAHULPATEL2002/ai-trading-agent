from datetime import datetime
from typing import Optional, Iterable, Sequence

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db_dependencies import get_db
from app.core.config import settings
from app.repositories.user_repositories import UserRepository
from app.auth import jwt as jwt_utils
from app.auth import authorization as authz
from app.auth import permissions


async def get_current_user(token: str = Depends(settings.OAUTH2_SCHEME), db: AsyncSession = Depends(get_db)):
    try:
        payload = jwt_utils.decode_token(token)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")

    if payload.get("type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")

    user = await UserRepository.get_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    return user


async def require_active_user(current_user=Depends(get_current_user)):
    if getattr(current_user, "is_active", True) is False:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")
    return current_user


def require_roles(*role_names: Sequence[str]):
    async def _dependency(current_user=Depends(require_active_user)):
        if not authz.has_any_role(current_user, role_names):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient privileges")
        return current_user

    return _dependency


def require_admin():
    return require_roles(permissions.ROLE_ADMIN)

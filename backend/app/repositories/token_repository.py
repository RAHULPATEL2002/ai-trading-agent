from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.refresh_token import RefreshToken


class TokenRepository:
    @staticmethod
    async def create(
        db: AsyncSession, jti: str, user_id: UUID, expires_delta: timedelta
    ) -> RefreshToken:
        expires_at = datetime.utcnow() + expires_delta
        token = RefreshToken(jti=jti, user_id=user_id, expires_at=expires_at)
        db.add(token)
        await db.commit()
        await db.refresh(token)
        return token

    @staticmethod
    async def revoke(db: AsyncSession, jti: str) -> bool:
        q = select(RefreshToken).where(RefreshToken.jti == jti)
        result = await db.execute(q)
        token = result.scalar_one_or_none()
        if token:
            token.revoked = True
            await db.commit()
            return True
        return False

    @staticmethod
    async def is_revoked(db: AsyncSession, jti: str) -> bool:
        q = select(RefreshToken).where(RefreshToken.jti == jti)
        result = await db.execute(q)
        token = result.scalar_one_or_none()
        if not token:
            return True
        if token.revoked:
            return True
        if token.expires_at <= datetime.utcnow():
            return True
        return False

    @staticmethod
    async def get_by_jti(db: AsyncSession, jti: str) -> Optional[RefreshToken]:
        q = select(RefreshToken).where(RefreshToken.jti == jti)
        result = await db.execute(q)
        return result.scalar_one_or_none()

    @staticmethod
    async def delete_expired(db: AsyncSession) -> int:
        now = datetime.utcnow()
        stmt = delete(RefreshToken).where(RefreshToken.expires_at <= now)
        result = await db.execute(stmt)
        await db.commit()
        return result.rowcount

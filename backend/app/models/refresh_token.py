from uuid import uuid4
from datetime import datetime, timedelta

from sqlalchemy import Column, String, DateTime, Boolean
from sqlalchemy.orm import relationship

from app.db.base import Base, GUID


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(
        GUID(),
        primary_key=True,
        default=uuid4,
        index=True,
    )
    jti = Column(String(255), unique=True, nullable=False, index=True)
    user_id = Column(
        GUID(),
        nullable=False,
    )
    revoked = Column(Boolean, default=False, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default="now()")
    expires_at = Column(DateTime(timezone=True), nullable=False)

    def is_expired(self) -> bool:
        return datetime.utcnow() >= self.expires_at

    def __repr__(self) -> str:
        return f"<RefreshToken(jti={self.jti}, user_id={self.user_id}, revoked={self.revoked})>"
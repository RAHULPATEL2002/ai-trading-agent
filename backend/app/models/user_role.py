from uuid import uuid4

from sqlalchemy import Column, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship

from app.db.base import Base, GUID


class UserRole(Base):
    __tablename__ = "user_roles"

    user_id = Column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )
    role_id = Column(
        GUID(),
        ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="user_roles",
        foreign_keys=[user_id],
    )
    role = relationship(
        "Role",
        back_populates="user_roles",
        foreign_keys=[role_id],
    )

    def __repr__(self) -> str:
        return f"<UserRole(user_id={self.user_id}, role_id={self.role_id})>"

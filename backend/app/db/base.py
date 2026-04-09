"""
Base model for all SQLAlchemy ORM models.

This module provides the declarative base that all ORM models should inherit from.
Using a separate import keeps database setup logic clean and models focused.
"""

from uuid import UUID as PyUUID
from sqlalchemy import TypeDecorator, String
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import declarative_base


class GUID(TypeDecorator):
    """Platform-independent GUID type.
    
    Uses PostgreSQL's native UUID type when connecting to PostgreSQL,
    and String(36) for SQLite and other databases.
    """
    impl = String(36)
    cache_ok = True

    def load_dialect_impl(self, dialect):
        """Return the appropriate type for the dialect."""
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PostgresUUID(as_uuid=True))
        return dialect.type_descriptor(String(36))

    def process_bind_param(self, value, dialect):
        """Process the value before binding to database."""
        if value is None:
            return None
        if isinstance(value, PyUUID):
            return str(value) if dialect.name != 'postgresql' else value
        return value

    def process_result_value(self, value, dialect):
        """Process the value when retrieving from database."""
        if value is None:
            return None
        if dialect.name == 'postgresql':
            return value
        return PyUUID(value) if isinstance(value, str) else value


# Base class for all ORM models
Base = declarative_base()

__all__ = ["Base", "GUID"]

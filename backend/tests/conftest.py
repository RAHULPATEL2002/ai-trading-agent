"""Pytest configuration and fixtures."""

import os
from typing import Generator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from fastapi.testclient import TestClient

from app import create_app
from app.core.database import Base


@pytest.fixture(scope="session")
def test_database_url() -> str:
    """Get test database URL."""
    return "sqlite:///:memory:"


@pytest.fixture(scope="session")
def test_engine(test_database_url: str):
    """Create test database engine."""
    engine = create_engine(
        test_database_url,
        connect_args={"check_same_thread": False},
        echo=False,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def test_session_factory(test_engine):
    """Create test session factory."""
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )
    return TestingSessionLocal


@pytest.fixture
def test_db(test_session_factory) -> Generator[Session, None, None]:
    """Get test database session."""
    session = test_session_factory()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def app(test_engine, test_session_factory):
    """Create test FastAPI application."""
    # Create app
    app = create_app()
    
    # Override dependencies with test versions
    from app.core.db_dependencies import get_db_session
    
    def override_get_db() -> Generator[Session, None, None]:
        session = test_session_factory()
        try:
            yield session
        finally:
            session.rollback()
            session.close()
    
    app.dependency_overrides[get_db_session] = override_get_db
    
    return app


@pytest.fixture
def client(app) -> TestClient:
    """Get test client."""
    return TestClient(app)


# Pytest markers
def pytest_configure(config):
    """Register custom pytest markers."""
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "e2e: End-to-end tests")

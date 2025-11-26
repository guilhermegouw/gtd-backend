from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.main import app


@pytest.fixture
def test_db() -> Generator[Session, None, None]:
    """Create a fresh SQLite database for each test.

    This ensures complete test isolation - each test gets its own
    database that is destroyed after the test completes.

    Yields:
        SQLAlchemy session connected to test database.
    """
    # Create in-memory SQLite database
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )

    # Create session factory
    testing_session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Create all tables (will be needed in Phase 1)
    # Base.metadata.create_all(bind=engine)

    # Create session
    db = testing_session_local()

    try:
        yield db
    finally:
        db.close()
        engine.dispose()


@pytest.fixture
def test_client() -> Generator[TestClient, None, None]:
    """Create FastAPI test client.

    Yields:
        TestClient instance for making HTTP requests to the app.
    """
    with TestClient(app) as client:
        yield client

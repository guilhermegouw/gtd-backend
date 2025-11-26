"""Integration tests for capture API."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.api.dependencies import get_current_active_user, get_db
from app.db.base import Base
from app.main import app
from app.models import User
from app.models.task import Task, TaskStatus


@pytest.fixture
def test_engine():
    """Create test database engine."""
    from sqlalchemy.pool import StaticPool

    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # Use StaticPool to ensure same connection is reused
    )
    Base.metadata.create_all(bind=engine)
    return engine


@pytest.fixture
def test_db_session(test_engine):
    """Create test database session."""
    testing_session_local = sessionmaker(
        autocommit=False, autoflush=False, bind=test_engine
    )
    session = testing_session_local()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def test_user(test_db_session: Session):
    """Create a test user."""
    user = User(
        email="test@example.com",
        hashed_password="hashed_password_here",
        email_verified=True,
    )
    test_db_session.add(user)
    test_db_session.commit()
    test_db_session.refresh(user)
    return user


@pytest.fixture
def client_with_db(test_db_session: Session, test_user: User):
    """Create test client with database dependency override."""

    def override_get_db():
        try:
            yield test_db_session
        finally:
            pass

    def override_get_current_active_user():
        return test_user

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_active_user] = override_get_current_active_user

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


def test_capture_task_success(client_with_db: TestClient, test_db_session: Session):
    """Test successful task capture."""
    # Arrange
    payload = {
        "title": "Buy groceries",
        "description": "Milk, eggs, bread",
    }

    # Act
    response = client_with_db.post("/api/gtd/capture", json=payload)

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]
    assert data["status"] == "INBOX"
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data

    # Verify in database
    task = test_db_session.query(Task).filter(Task.id == data["id"]).first()
    assert task is not None
    assert task.title == payload["title"]
    assert task.status == TaskStatus.INBOX


def test_capture_task_title_only(client_with_db: TestClient):
    """Test capturing task with title only."""
    # Arrange
    payload = {"title": "Quick task"}

    # Act
    response = client_with_db.post("/api/gtd/capture", json=payload)

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Quick task"
    assert data["description"] is None


def test_capture_task_empty_title(client_with_db: TestClient):
    """Test rejection of empty title."""
    # Arrange
    payload = {"title": "   "}

    # Act
    response = client_with_db.post("/api/gtd/capture", json=payload)

    # Assert
    assert response.status_code == 422
    assert "Title cannot be empty" in response.text


def test_capture_task_title_too_long(client_with_db: TestClient):
    """Test rejection of title over 500 characters."""
    # Arrange
    payload = {"title": "a" * 501}

    # Act
    response = client_with_db.post("/api/gtd/capture", json=payload)

    # Assert
    assert response.status_code == 422
    assert "500" in response.text


def test_capture_task_description_too_long(client_with_db: TestClient):
    """Test rejection of description over 10,000 characters."""
    # Arrange
    payload = {
        "title": "Test task",
        "description": "a" * 10001,
    }

    # Act
    response = client_with_db.post("/api/gtd/capture", json=payload)

    # Assert
    assert response.status_code == 422
    assert "10000" in response.text


def test_capture_task_unauthenticated():
    """Test capture without authentication."""
    # Arrange
    payload = {"title": "Test task"}

    with TestClient(app) as client:
        # Act
        response = client.post("/api/gtd/capture", json=payload)

        # Assert
        assert response.status_code == 403


def test_capture_task_missing_title(client_with_db: TestClient):
    """Test capture with missing title field."""
    # Arrange
    payload = {}

    # Act
    response = client_with_db.post("/api/gtd/capture", json=payload)

    # Assert
    assert response.status_code == 422


def test_capture_task_stored_in_database(
    client_with_db: TestClient, test_db_session: Session, test_user: User
):
    """Test that captured task is correctly stored in database."""
    # Arrange
    payload = {"title": "Database test task"}

    # Act
    response = client_with_db.post("/api/gtd/capture", json=payload)
    task_id = response.json()["id"]

    # Assert
    task = test_db_session.query(Task).filter(Task.id == task_id).first()
    assert task is not None
    assert task.title == "Database test task"
    assert task.status == TaskStatus.INBOX
    assert task.user_id == test_user.id


def test_capture_task_whitespace_trimmed(
    client_with_db: TestClient, test_db_session: Session
):
    """Test that whitespace is trimmed from title."""
    # Arrange
    payload = {"title": "  Trimmed title  "}

    # Act
    response = client_with_db.post("/api/gtd/capture", json=payload)

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Trimmed title"


def test_capture_task_with_special_characters(client_with_db: TestClient):
    """Test capturing task with special characters."""
    # Arrange
    payload = {
        "title": "Buy @#$%^& items!",
        "description": 'Special chars: <>?:"{}|',
    }

    # Act
    response = client_with_db.post("/api/gtd/capture", json=payload)

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]


def test_capture_task_with_unicode(client_with_db: TestClient):
    """Test capturing task with unicode characters."""
    # Arrange
    payload = {
        "title": "Comprar leche 🥛",
        "description": "Café ☕ y pan 🍞",
    }

    # Act
    response = client_with_db.post("/api/gtd/capture", json=payload)

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]


def test_capture_multiple_tasks(
    client_with_db: TestClient, test_db_session: Session, test_user: User
):
    """Test capturing multiple tasks."""
    # Arrange
    tasks = [
        {"title": "Task 1"},
        {"title": "Task 2"},
        {"title": "Task 3"},
    ]

    # Act
    for task_data in tasks:
        response = client_with_db.post("/api/gtd/capture", json=task_data)
        assert response.status_code == 201

    # Assert
    all_tasks = test_db_session.query(Task).filter(Task.user_id == test_user.id).all()
    assert len(all_tasks) == 3
    assert all(task.status == TaskStatus.INBOX for task in all_tasks)

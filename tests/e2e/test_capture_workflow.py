"""End-to-end tests for capture workflow."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.api.dependencies import get_db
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
def client_with_db(test_db_session: Session):
    """Create test client with database dependency override."""

    def override_get_db():
        try:
            yield test_db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


def test_complete_capture_workflow(
    client_with_db: TestClient, test_db_session: Session
):
    """Test complete workflow: register → verify → login → capture → verify in DB."""
    # Step 1: Register user
    register_response = client_with_db.post(
        "/api/auth/register",
        json={
            "email": "gtd_user@example.com",
            "password": "SecurePass123",
        },
    )
    assert register_response.status_code == 201

    # Step 2: Manually verify email (in real flow this would be via token)
    user = (
        test_db_session.query(User).filter(User.email == "gtd_user@example.com").first()
    )
    assert user is not None
    user.email_verified = True
    test_db_session.commit()

    # Step 3: Login
    login_response = client_with_db.post(
        "/api/auth/login",
        json={
            "email": "gtd_user@example.com",
            "password": "SecurePass123",
        },
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Step 4: Capture task
    capture_response = client_with_db.post(
        "/api/gtd/capture",
        json={
            "title": "Complete GTD setup",
            "description": "Read Getting Things Done book",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert capture_response.status_code == 201
    task_data = capture_response.json()

    # Step 5: Verify task in database
    task = test_db_session.query(Task).filter(Task.id == task_data["id"]).first()
    assert task is not None
    assert task.title == "Complete GTD setup"
    assert task.description == "Read Getting Things Done book"
    assert task.status == TaskStatus.INBOX
    assert str(task.user_id) == login_response.json()["user"]["id"]


def test_capture_workflow_user_isolation(
    client_with_db: TestClient, test_db_session: Session
):
    """Test that tasks are isolated between users."""
    # Create and verify two users
    users_data = [
        {"email": "user1@example.com", "password": "SecurePass123"},
        {"email": "user2@example.com", "password": "SecurePass456"},
    ]

    tokens = []
    user_ids = []

    for user_data in users_data:
        # Register
        register_response = client_with_db.post(
            "/api/auth/register",
            json=user_data,
        )
        assert register_response.status_code == 201

        # Manually verify email
        user = (
            test_db_session.query(User).filter(User.email == user_data["email"]).first()
        )
        user.email_verified = True
        test_db_session.commit()
        user_ids.append(str(user.id))

        # Login
        login_response = client_with_db.post(
            "/api/auth/login",
            json=user_data,
        )
        assert login_response.status_code == 200
        tokens.append(login_response.json()["access_token"])

    # User 1 captures a task
    user1_task = client_with_db.post(
        "/api/gtd/capture",
        json={"title": "User 1 task"},
        headers={"Authorization": f"Bearer {tokens[0]}"},
    )
    assert user1_task.status_code == 201

    # User 2 captures a task
    user2_task = client_with_db.post(
        "/api/gtd/capture",
        json={"title": "User 2 task"},
        headers={"Authorization": f"Bearer {tokens[1]}"},
    )
    assert user2_task.status_code == 201

    # Verify tasks are associated with correct users
    user1_tasks = test_db_session.query(Task).filter(Task.user_id == user_ids[0]).all()
    user2_tasks = test_db_session.query(Task).filter(Task.user_id == user_ids[1]).all()

    assert len(user1_tasks) == 1
    assert len(user2_tasks) == 1
    assert user1_tasks[0].title == "User 1 task"
    assert user2_tasks[0].title == "User 2 task"


def test_capture_multiple_tasks_same_user(
    client_with_db: TestClient, test_db_session: Session
):
    """Test capturing multiple tasks for the same user."""
    # Register and verify user
    client_with_db.post(
        "/api/auth/register",
        json={
            "email": "multiuser@example.com",
            "password": "SecurePass123",
        },
    )

    user = (
        test_db_session.query(User)
        .filter(User.email == "multiuser@example.com")
        .first()
    )
    user.email_verified = True
    test_db_session.commit()

    # Login
    login_response = client_with_db.post(
        "/api/auth/login",
        json={
            "email": "multiuser@example.com",
            "password": "SecurePass123",
        },
    )
    token = login_response.json()["access_token"]

    # Capture multiple tasks
    tasks_to_capture = [
        {"title": "Task 1", "description": "First task"},
        {"title": "Task 2", "description": "Second task"},
        {"title": "Task 3", "description": "Third task"},
    ]

    for task_data in tasks_to_capture:
        response = client_with_db.post(
            "/api/gtd/capture",
            json=task_data,
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 201

    # Verify all tasks in database
    all_tasks = test_db_session.query(Task).filter(Task.user_id == user.id).all()
    assert len(all_tasks) == 3
    assert all(task.status == TaskStatus.INBOX for task in all_tasks)
    assert {task.title for task in all_tasks} == {"Task 1", "Task 2", "Task 3"}


def test_capture_without_verification_fails(
    client_with_db: TestClient, test_db_session: Session
):
    """Test that unverified users cannot capture tasks."""
    # Register user
    client_with_db.post(
        "/api/auth/register",
        json={
            "email": "unverified@example.com",
            "password": "SecurePass123",
        },
    )

    # Login without verifying email
    login_response = client_with_db.post(
        "/api/auth/login",
        json={
            "email": "unverified@example.com",
            "password": "SecurePass123",
        },
    )

    # Try to capture task (should fail because email not verified)
    if login_response.status_code == 200:
        token = login_response.json()["access_token"]
        capture_response = client_with_db.post(
            "/api/gtd/capture",
            json={"title": "Should fail"},
            headers={"Authorization": f"Bearer {token}"},
        )
        # Should be rejected by get_current_active_user dependency
        assert capture_response.status_code == 401


def test_rapid_task_capture(client_with_db: TestClient, test_db_session: Session):
    """Test rapid successive task captures (simulates real GTD usage)."""
    # Register and verify user
    client_with_db.post(
        "/api/auth/register",
        json={
            "email": "rapid@example.com",
            "password": "SecurePass123",
        },
    )

    user = test_db_session.query(User).filter(User.email == "rapid@example.com").first()
    user.email_verified = True
    test_db_session.commit()

    # Login
    login_response = client_with_db.post(
        "/api/auth/login",
        json={
            "email": "rapid@example.com",
            "password": "SecurePass123",
        },
    )
    token = login_response.json()["access_token"]

    # Rapidly capture 10 tasks
    for i in range(10):
        response = client_with_db.post(
            "/api/gtd/capture",
            json={"title": f"Rapid task {i + 1}"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 201

    # Verify all tasks created
    all_tasks = test_db_session.query(Task).filter(Task.user_id == user.id).all()
    assert len(all_tasks) == 10
    assert all(task.status == TaskStatus.INBOX for task in all_tasks)

"""Unit tests for CaptureService."""

import uuid
from unittest.mock import Mock

import pytest
from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.models.task import TaskStatus
from app.services.capture_service import CaptureService


@pytest.fixture
def mock_db():
    """Mock database session."""
    db = Mock()
    db.add = Mock()
    db.commit = Mock()
    db.refresh = Mock()
    db.rollback = Mock()
    return db


@pytest.fixture
def test_user_id():
    """Test user UUID."""
    return uuid.uuid4()


def test_create_task_with_title_only(mock_db, test_user_id):
    """Test creating task with title only."""
    # Arrange
    service = CaptureService(mock_db)
    title = "Buy milk"

    # Mock task creation
    def mock_refresh(task):
        task.id = uuid.uuid4()
        task.created_at = "2025-11-19T10:30:00"
        task.updated_at = "2025-11-19T10:30:00"

    mock_db.refresh.side_effect = mock_refresh

    # Act
    task = service.create_task(
        user_id=test_user_id,
        title=title,
    )

    # Assert
    assert task.title == title
    assert task.description is None
    assert task.status == TaskStatus.INBOX
    assert task.user_id == test_user_id
    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()


def test_create_task_with_title_and_description(mock_db, test_user_id):
    """Test creating task with title and description."""
    # Arrange
    service = CaptureService(mock_db)
    title = "Buy milk"
    description = "Whole milk, 2 gallons"

    def mock_refresh(task):
        task.id = uuid.uuid4()
        task.created_at = "2025-11-19T10:30:00"
        task.updated_at = "2025-11-19T10:30:00"

    mock_db.refresh.side_effect = mock_refresh

    # Act
    task = service.create_task(
        user_id=test_user_id,
        title=title,
        description=description,
    )

    # Assert
    assert task.title == title
    assert task.description == description
    assert task.status == TaskStatus.INBOX
    assert task.user_id == test_user_id


def test_create_task_database_error(mock_db, test_user_id):
    """Test handling database error during task creation."""
    # Arrange
    service = CaptureService(mock_db)
    mock_db.commit.side_effect = SQLAlchemyError("Database connection failed")

    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        service.create_task(
            user_id=test_user_id,
            title="Test task",
        )

    assert exc_info.value.status_code == 500
    assert "Failed to create task" in exc_info.value.detail
    mock_db.rollback.assert_called_once()


def test_create_task_sets_inbox_status(mock_db, test_user_id):
    """Test that created task always has INBOX status."""
    # Arrange
    service = CaptureService(mock_db)

    def mock_refresh(task):
        task.id = uuid.uuid4()

    mock_db.refresh.side_effect = mock_refresh

    # Act
    task = service.create_task(
        user_id=test_user_id,
        title="Any title",
    )

    # Assert
    assert task.status == TaskStatus.INBOX


def test_create_task_calls_db_methods_in_order(mock_db, test_user_id):
    """Test that database methods are called in correct order."""
    # Arrange
    service = CaptureService(mock_db)
    call_order = []

    def track_add(task):
        call_order.append("add")

    def track_commit():
        call_order.append("commit")

    def track_refresh(task):
        call_order.append("refresh")
        task.id = uuid.uuid4()

    mock_db.add.side_effect = track_add
    mock_db.commit.side_effect = track_commit
    mock_db.refresh.side_effect = track_refresh

    # Act
    service.create_task(user_id=test_user_id, title="Test")

    # Assert
    assert call_order == ["add", "commit", "refresh"]


def test_create_task_with_none_description(mock_db, test_user_id):
    """Test creating task with explicitly None description."""
    # Arrange
    service = CaptureService(mock_db)

    def mock_refresh(task):
        task.id = uuid.uuid4()

    mock_db.refresh.side_effect = mock_refresh

    # Act
    task = service.create_task(
        user_id=test_user_id,
        title="Test task",
        description=None,
    )

    # Assert
    assert task.description is None


def test_create_task_preserves_user_id(mock_db, test_user_id):
    """Test that user_id is correctly preserved."""
    # Arrange
    service = CaptureService(mock_db)
    specific_user_id = uuid.uuid4()

    def mock_refresh(task):
        task.id = uuid.uuid4()

    mock_db.refresh.side_effect = mock_refresh

    # Act
    task = service.create_task(
        user_id=specific_user_id,
        title="Test",
    )

    # Assert
    assert task.user_id == specific_user_id

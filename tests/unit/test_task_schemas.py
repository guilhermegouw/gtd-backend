"""Unit tests for task Pydantic schemas."""

import pytest
from pydantic import ValidationError

from app.schemas.task import TaskCapture


def test_task_capture_with_valid_title():
    """Test TaskCapture with valid title."""
    # Arrange & Act
    task = TaskCapture(title="Buy milk")

    # Assert
    assert task.title == "Buy milk"
    assert task.description is None


def test_task_capture_with_title_and_description():
    """Test TaskCapture with title and description."""
    # Arrange & Act
    task = TaskCapture(
        title="Buy milk",
        description="Whole milk, 2 gallons",
    )

    # Assert
    assert task.title == "Buy milk"
    assert task.description == "Whole milk, 2 gallons"


def test_task_capture_validates_empty_title():
    """Test that empty title is rejected."""
    # Arrange & Act & Assert
    with pytest.raises(ValueError, match="Title cannot be empty"):
        TaskCapture(title="   ")


def test_task_capture_validates_whitespace_only_title():
    """Test that whitespace-only title is rejected."""
    # Arrange & Act & Assert
    with pytest.raises(ValueError, match="Title cannot be empty"):
        TaskCapture(title="     ")


def test_task_capture_strips_whitespace_from_title():
    """Test that whitespace is stripped from title."""
    # Arrange & Act
    task = TaskCapture(title="  Buy milk  ")

    # Assert
    assert task.title == "Buy milk"


def test_task_capture_validates_title_max_length():
    """Test that title over 500 characters is rejected."""
    # Arrange
    long_title = "a" * 501

    # Act & Assert
    with pytest.raises(ValidationError) as exc_info:
        TaskCapture(title=long_title)

    errors = exc_info.value.errors()
    assert any("500" in str(error) for error in errors)


def test_task_capture_accepts_title_at_max_length():
    """Test that title with exactly 500 characters is accepted."""
    # Arrange
    max_title = "a" * 500

    # Act
    task = TaskCapture(title=max_title)

    # Assert
    assert len(task.title) == 500


def test_task_capture_validates_description_max_length():
    """Test that description over 10,000 characters is rejected."""
    # Arrange
    long_description = "a" * 10001

    # Act & Assert
    with pytest.raises(ValidationError) as exc_info:
        TaskCapture(title="Valid title", description=long_description)

    errors = exc_info.value.errors()
    assert any("10000" in str(error) for error in errors)


def test_task_capture_accepts_description_at_max_length():
    """Test that description with exactly 10,000 characters is accepted."""
    # Arrange
    max_description = "a" * 10000

    # Act
    task = TaskCapture(title="Valid title", description=max_description)

    # Assert
    assert task.description is not None
    assert len(task.description) == 10000


def test_task_capture_requires_title():
    """Test that title field is required."""
    # Arrange & Act & Assert
    with pytest.raises(ValidationError) as exc_info:
        TaskCapture(title=None)  # type: ignore[arg-type]

    errors = exc_info.value.errors()
    assert any(error["loc"] == ("title",) for error in errors)


def test_task_capture_description_is_optional():
    """Test that description field is optional."""
    # Arrange & Act
    task = TaskCapture(title="Test")

    # Assert
    assert task.description is None


def test_task_capture_with_empty_string_description():
    """Test that empty string description is allowed."""
    # Arrange & Act
    task = TaskCapture(title="Test", description="")

    # Assert
    assert task.description == ""


def test_task_capture_validates_title_min_length():
    """Test that title must have at least 1 character."""
    # Arrange & Act & Assert
    with pytest.raises(ValidationError) as exc_info:
        TaskCapture(title="")

    errors = exc_info.value.errors()
    assert any("at least 1 character" in str(error).lower() for error in errors)


def test_task_capture_with_special_characters_in_title():
    """Test that special characters are allowed in title."""
    # Arrange
    title = "Buy @#$%^& special items!"

    # Act
    task = TaskCapture(title=title)

    # Assert
    assert task.title == title


def test_task_capture_with_unicode_in_title():
    """Test that unicode characters are allowed in title."""
    # Arrange
    title = "Comprar leche 🥛"

    # Act
    task = TaskCapture(title=title)

    # Assert
    assert task.title == title

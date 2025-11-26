# Implementation Plan: GTD Capture API - Quick Task Inbox Entry

**Generated:** 2025-11-19
**Spec:** `specs/tickets/feature-capture/spec.yaml`
**Ticket Type:** Feature
**Estimated Effort:** 9-11 hours (High confidence)

---

## Executive Summary

This feature implements the foundational entry point for the Zen GTD workflow: a minimal, frictionless API endpoint that allows authenticated users to quickly capture tasks into their inbox. The implementation follows the service layer pattern with thin route handlers, comprehensive Pydantic validation, and JWT-based authentication.

**Key Deliverables:**
- `POST /api/gtd/capture` endpoint for creating tasks in INBOX status
- TaskCapture (request) and TaskResponse (response) Pydantic schemas with validation
- CaptureService with business logic for task creation and validation
- Comprehensive test suite achieving >90% coverage (unit, integration, E2E)

---

## Technical Decisions

### Decision 1: Service Layer Pattern
**Choice:** Implement thin router with business logic in CaptureService
**Rationale:** Follows established project architecture (per CLAUDE.md). Separates concerns, makes testing easier, and aligns with existing auth router pattern. Service layer enables reuse across different interfaces (API, CLI, etc.).
**Alternatives Considered:**
- Direct ORM in router: Rejected - violates separation of concerns, harder to test
- Repository pattern: Rejected - overkill for simple CRUD, adds unnecessary complexity

### Decision 2: Synchronous Database Operations
**Choice:** Use synchronous SQLAlchemy with psycopg2-binary
**Rationale:** Per CLAUDE.md: "Synchronous database operations: Using psycopg2-binary for simplicity, can migrate to async (asyncpg) if performance requires." Simple INSERT operation will easily meet <200ms requirement. Keeps implementation straightforward.
**Alternatives Considered:**
- Async SQLAlchemy with asyncpg: Rejected for initial implementation - added complexity without proven need

### Decision 3: Pydantic Field Validators for Complex Validation
**Choice:** Use Pydantic Field + field_validator for title/description validation
**Rationale:** Follows pattern from `app/schemas/auth.py` (password validation). Provides clear, automatic error messages. Validates at request boundary before hitting service layer.
**Alternatives Considered:**
- Manual validation in service: Rejected - duplicates Pydantic's capabilities, less declarative

### Decision 4: Return 201 Created with Full Task Object
**Choice:** POST endpoint returns 201 status with complete TaskResponse
**Rationale:** RESTful convention for resource creation. Spec requires "API returns complete task object" for client confirmation, undo functionality, and offline sync support.
**Alternatives Considered:**
- 200 OK: Rejected - 201 is correct HTTP semantics for creation
- Return only task ID: Rejected - spec explicitly requires full object

### Decision 5: Use get_current_active_user Dependency
**Choice:** Require email-verified users for capture (get_current_active_user)
**Rationale:** Prevents unverified accounts from polluting the task database. Aligns with existing auth pattern (see `app/api/dependencies.py:72`). Provides better security posture.
**Alternatives Considered:**
- Use get_current_user: Rejected - allows unverified users to create tasks

---

## File Structure

### New Files to Create

1. **`app/api/routers/capture.py`**
   - Purpose: Router for GTD capture endpoints
   - Key components:
     - `router = APIRouter(prefix="/api/gtd", tags=["GTD - Capture"])`
     - `async def capture_task()` - POST /api/gtd/capture endpoint

2. **`app/services/capture_service.py`**
   - Purpose: Business logic for task capture
   - Key components:
     - `CaptureService` class
     - `create_task(user_id, title, description)` method
     - Validation logic for title (whitespace, length)

3. **`app/schemas/task.py`**
   - Purpose: Pydantic schemas for task request/response
   - Key components:
     - `TaskCapture` - Request schema with validation
     - `TaskResponse` - Response schema for task object

4. **`tests/unit/test_capture_service.py`**
   - Purpose: Unit tests for CaptureService
   - Key components: Test cases for validation, task creation, edge cases

5. **`tests/integration/test_capture_api.py`**
   - Purpose: Integration tests for capture endpoint
   - Key components: API endpoint tests with database

6. **`tests/e2e/test_capture_workflow.py`**
   - Purpose: End-to-end tests for complete capture workflow
   - Key components: Full workflow from auth to task in database

### Existing Files to Modify

1. **`app/main.py`**
   - Changes: Import and register capture router
   - Location: After line 44 (`app.include_router(auth.router)`)
   - Add: `from app.api.routers import capture` and `app.include_router(capture.router)`

2. **`app/schemas/__init__.py`**
   - Changes: Export task schemas
   - Location: Add exports for TaskCapture, TaskResponse

### Files to Reference for Patterns

1. **`app/api/routers/auth.py`**
   - Pattern: Router structure, async endpoints, dependency injection
   - Reason: Established pattern for this project

2. **`app/schemas/auth.py`**
   - Pattern: Pydantic schemas with field_validator
   - Reason: Shows validation pattern for password (similar to title/description validation)

3. **`app/api/dependencies.py`**
   - Pattern: Dependency injection for db session and auth
   - Reason: Reuse get_db and get_current_active_user

---

## Data Models & API Contracts

### Database Schema

No schema changes needed. Using existing Task model:

```sql
-- Existing tasks table (no modifications)
-- Reference: app/models/task.py
TABLE tasks (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title VARCHAR(500) NOT NULL,
  description TEXT NULL,
  status VARCHAR(50) NOT NULL DEFAULT 'INBOX',
  -- ... other fields (project_id, context_id, etc.)
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes (existing):
-- INDEX idx_tasks_user_id ON tasks(user_id)
-- INDEX idx_tasks_status ON tasks(status)
```

### Type Definitions

```python
# app/schemas/task.py

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class TaskCapture(BaseModel):
    """Schema for capturing a new task."""

    title: str = Field(
        min_length=1,
        max_length=500,
        description="Task title",
    )
    description: Optional[str] = Field(
        default=None,
        max_length=10000,
        description="Optional task description",
    )

    @field_validator("title")
    @classmethod
    def validate_title_not_empty(cls, v: str) -> str:
        """Validate title is not empty or whitespace only."""
        if not v or not v.strip():
            raise ValueError("Title cannot be empty or whitespace only")
        return v.strip()


class TaskResponse(BaseModel):
    """Schema for task response."""

    id: UUID
    user_id: UUID
    title: str
    description: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

### API Contracts

**Endpoint: `POST /api/gtd/capture`**

Request Headers:
```
Authorization: Bearer <jwt_access_token>
Content-Type: application/json
```

Request Body:
```json
{
  "title": "Buy groceries for the week",
  "description": "Milk, eggs, bread, vegetables for meal prep"
}
```

Response (Success - 201 Created):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "title": "Buy groceries for the week",
  "description": "Milk, eggs, bread, vegetables for meal prep",
  "status": "INBOX",
  "created_at": "2025-11-19T10:30:00.000Z",
  "updated_at": "2025-11-19T10:30:00.000Z"
}
```

Response (Error - 400 Bad Request - Empty Title):
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "title"],
      "msg": "Title cannot be empty or whitespace only",
      "input": "   "
    }
  ]
}
```

Response (Error - 400 Bad Request - Title Too Long):
```json
{
  "detail": [
    {
      "type": "string_too_long",
      "loc": ["body", "title"],
      "msg": "String should have at most 500 characters",
      "input": "<string with 501+ chars>",
      "ctx": {"max_length": 500}
    }
  ]
}
```

Response (Error - 400 Bad Request - Description Too Long):
```json
{
  "detail": [
    {
      "type": "string_too_long",
      "loc": ["body", "description"],
      "msg": "String should have at most 10000 characters",
      "input": "<string with 10001+ chars>",
      "ctx": {"max_length": 10000}
    }
  ]
}
```

Response (Error - 401 Unauthorized):
```json
{
  "detail": "Could not validate credentials"
}
```

Response (Error - 500 Internal Server Error):
```json
{
  "detail": "Failed to create task. Please try again."
}
```

---

## Implementation Steps

Execute these steps in order. Each step has a clear outcome.

### Step 1: Create Task Pydantic Schemas
**Outcome:** Reusable, validated schemas for task capture requests and responses

**Details:**
- Create `app/schemas/task.py`
- Define `TaskCapture` with Field validators for title (1-500 chars, no whitespace-only) and description (max 10k chars)
- Define `TaskResponse` with all task fields for API response
- Use `field_validator` for custom title validation (no whitespace-only strings)
- Add `from_attributes = True` config for SQLAlchemy model conversion

**Code Example:**
```python
# app/schemas/task.py
"""Pydantic schemas for tasks."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class TaskCapture(BaseModel):
    """Schema for capturing a new task."""

    title: str = Field(
        min_length=1,
        max_length=500,
        description="Task title",
    )
    description: Optional[str] = Field(
        default=None,
        max_length=10000,
        description="Optional task description",
    )

    @field_validator("title")
    @classmethod
    def validate_title_not_empty(cls, v: str) -> str:
        """Validate title is not empty or whitespace only."""
        if not v or not v.strip():
            raise ValueError("Title cannot be empty or whitespace only")
        return v.strip()


class TaskResponse(BaseModel):
    """Schema for task response."""

    id: UUID
    user_id: UUID
    title: str
    description: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

**Validation:**
- Import schemas in Python REPL
- Test: `TaskCapture(title="Test")` → Success
- Test: `TaskCapture(title="   ")` → ValueError
- Test: `TaskCapture(title="a" * 501)` → ValidationError

---

### Step 2: Create CaptureService with Task Creation Logic
**Outcome:** Service layer handling task creation business logic

**Details:**
- Create `app/services/capture_service.py`
- Define `CaptureService` class with `__init__(self, db: Session)`
- Implement `create_task(user_id: UUID, title: str, description: Optional[str]) -> Task`
- Create Task instance with status=INBOX
- Commit to database with proper error handling
- Return created Task model instance

**Code Example:**
```python
# app/services/capture_service.py
"""Service for GTD capture workflow."""

from typing import Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus


class CaptureService:
    """Service for capturing tasks into GTD inbox."""

    def __init__(self, db: Session):
        """Initialize capture service.

        Args:
            db: Database session
        """
        self.db = db

    def create_task(
        self,
        user_id: UUID,
        title: str,
        description: Optional[str] = None,
    ) -> Task:
        """Create a new task in inbox.

        Args:
            user_id: User ID who owns the task
            title: Task title (already validated by Pydantic)
            description: Optional task description

        Returns:
            Created task

        Raises:
            HTTPException: If database operation fails
        """
        try:
            # Create task with INBOX status
            task = Task(
                user_id=user_id,
                title=title,
                description=description,
                status=TaskStatus.INBOX,
            )

            # Add to database
            self.db.add(task)
            self.db.commit()
            self.db.refresh(task)

            return task

        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create task. Please try again.",
            ) from e
```

**Validation:**
- Unit test: Create service with mock db session
- Unit test: Call create_task, verify Task instance created with correct fields
- Unit test: Simulate SQLAlchemyError, verify HTTPException raised

---

### Step 3: Create Capture Router with POST Endpoint
**Outcome:** API endpoint accepting capture requests and returning created tasks

**Details:**
- Create `app/api/routers/capture.py`
- Define APIRouter with prefix="/api/gtd" and tags=["GTD - Capture"]
- Create async `capture_task` endpoint
- Use dependencies: get_db for session, get_current_active_user for auth
- Instantiate CaptureService with db session
- Call service.create_task with current_user.id, request data
- Return TaskResponse with 201 Created status

**Code Example:**
```python
# app/api/routers/capture.py
"""API endpoints for GTD capture workflow."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user, get_db
from app.models import User
from app.schemas.task import TaskCapture, TaskResponse
from app.services.capture_service import CaptureService

router = APIRouter(prefix="/api/gtd", tags=["GTD - Capture"])


@router.post("/capture", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def capture_task(
    task_data: TaskCapture,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> TaskResponse:
    """
    Capture a new task into inbox.

    Creates a task with INBOX status for the authenticated user.
    This is Phase 1 of the GTD workflow: quick, frictionless capture.

    Args:
        task_data: Task title and optional description
        db: Database session
        current_user: Authenticated user

    Returns:
        Created task with id, status, and timestamps

    Raises:
        HTTPException 400: Invalid request data
        HTTPException 401: Unauthenticated or unverified user
        HTTPException 500: Database error
    """
    capture_service = CaptureService(db)
    task = capture_service.create_task(
        user_id=current_user.id,
        title=task_data.title,
        description=task_data.description,
    )
    return TaskResponse.from_orm(task)
```

**Validation:**
- Import router, verify no syntax errors
- Check router.routes to confirm endpoint registered

---

### Step 4: Register Capture Router in Main Application
**Outcome:** Capture endpoint available in FastAPI application

**Details:**
- Open `app/main.py`
- Import capture router: `from app.api.routers import capture`
- Register router after auth router: `app.include_router(capture.router)`
- Verify order: auth router first, then capture router

**Code Example:**
```python
# app/main.py (lines 5-6, 44-45)

from app.api.routers import auth, capture  # Add capture import
from app.core.config import settings

# ... (rest of file)

    # Register routers
    app.include_router(auth.router)
    app.include_router(capture.router)  # Add this line

    # Health check endpoint
    @app.get("/health")
```

**Validation:**
- Start server: `poetry run uvicorn app.main:app --reload`
- Check FastAPI docs: http://localhost:8000/docs
- Verify "GTD - Capture" section with POST /api/gtd/capture endpoint

---

### Step 5: Update Schema __init__.py for Exports
**Outcome:** Task schemas easily importable from app.schemas

**Details:**
- Open `app/schemas/__init__.py`
- Add task schema exports
- Follow pattern from auth exports

**Code Example:**
```python
# app/schemas/__init__.py
"""Pydantic schemas package."""

from app.schemas.auth import (
    EmailVerification,
    GoogleCallback,
    GoogleIDToken,
    PasswordResetComplete,
    PasswordResetRequest,
    Token,
    TokenRefresh,
    UserLogin,
    UserRegister,
    UserResponse,
)
from app.schemas.task import TaskCapture, TaskResponse

__all__ = [
    # Auth schemas
    "EmailVerification",
    "GoogleCallback",
    "GoogleIDToken",
    "PasswordResetComplete",
    "PasswordResetRequest",
    "Token",
    "TokenRefresh",
    "UserLogin",
    "UserRegister",
    "UserResponse",
    # Task schemas
    "TaskCapture",
    "TaskResponse",
]
```

**Validation:**
- Import: `from app.schemas import TaskCapture, TaskResponse`
- Verify no import errors

---

### Step 6: Write Unit Tests for CaptureService
**Outcome:** CaptureService business logic tested in isolation

**Details:**
- Create `tests/unit/test_capture_service.py`
- Write fixtures for mock db session and test user_id
- Test valid capture with title only
- Test valid capture with title + description
- Test task created with INBOX status
- Test task associated with correct user_id
- Test database error handling (SQLAlchemyError)

**Code Example:**
```python
# tests/unit/test_capture_service.py
"""Unit tests for CaptureService."""

import uuid
from unittest.mock import Mock, patch

import pytest
from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.models.task import Task, TaskStatus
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
```

**Validation:**
- Run: `poetry run pytest tests/unit/test_capture_service.py -v`
- All tests should pass
- Coverage for CaptureService should be >90%

---

### Step 7: Write Integration Tests for Capture API
**Outcome:** Capture endpoint tested with real database and auth

**Details:**
- Create `tests/integration/test_capture_api.py`
- Use TestClient from fastapi.testclient
- Create fixtures for test database, test user, and auth token
- Test POST /api/gtd/capture with valid auth → 201 Created
- Test POST with missing title → 400 Bad Request
- Test POST with empty/whitespace title → 400 Bad Request
- Test POST with title >500 chars → 400 Bad Request
- Test POST with description >10k chars → 400 Bad Request
- Test POST without auth token → 401 Unauthorized
- Test POST with invalid auth token → 401 Unauthorized
- Verify task stored in database with correct fields

**Code Example:**
```python
# tests/integration/test_capture_api.py
"""Integration tests for capture API."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.main import app
from app.models.task import TaskStatus


# Fixtures setup (test database, test user, auth token)
# ... (fixture code here)


def test_capture_task_success(client, auth_headers, test_db):
    """Test successful task capture."""
    # Arrange
    payload = {
        "title": "Buy groceries",
        "description": "Milk, eggs, bread",
    }

    # Act
    response = client.post(
        "/api/gtd/capture",
        json=payload,
        headers=auth_headers,
    )

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]
    assert data["status"] == "INBOX"
    assert "id" in data
    assert "created_at" in data

    # Verify in database
    from app.models.task import Task
    task = test_db.query(Task).filter(Task.id == data["id"]).first()
    assert task is not None
    assert task.title == payload["title"]
    assert task.status == TaskStatus.INBOX


def test_capture_task_title_only(client, auth_headers):
    """Test capturing task with title only."""
    # Arrange
    payload = {"title": "Quick task"}

    # Act
    response = client.post(
        "/api/gtd/capture",
        json=payload,
        headers=auth_headers,
    )

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Quick task"
    assert data["description"] is None


def test_capture_task_empty_title(client, auth_headers):
    """Test rejection of empty title."""
    # Arrange
    payload = {"title": "   "}

    # Act
    response = client.post(
        "/api/gtd/capture",
        json=payload,
        headers=auth_headers,
    )

    # Assert
    assert response.status_code == 400
    assert "Title cannot be empty" in response.text


def test_capture_task_title_too_long(client, auth_headers):
    """Test rejection of title over 500 characters."""
    # Arrange
    payload = {"title": "a" * 501}

    # Act
    response = client.post(
        "/api/gtd/capture",
        json=payload,
        headers=auth_headers,
    )

    # Assert
    assert response.status_code == 400
    assert "500 characters" in response.text


def test_capture_task_description_too_long(client, auth_headers):
    """Test rejection of description over 10,000 characters."""
    # Arrange
    payload = {
        "title": "Test task",
        "description": "a" * 10001,
    }

    # Act
    response = client.post(
        "/api/gtd/capture",
        json=payload,
        headers=auth_headers,
    )

    # Assert
    assert response.status_code == 400
    assert "10000 characters" in response.text


def test_capture_task_unauthenticated(client):
    """Test capture without authentication."""
    # Arrange
    payload = {"title": "Test task"}

    # Act
    response = client.post("/api/gtd/capture", json=payload)

    # Assert
    assert response.status_code == 401


def test_capture_task_invalid_token(client):
    """Test capture with invalid token."""
    # Arrange
    payload = {"title": "Test task"}
    headers = {"Authorization": "Bearer invalid_token_here"}

    # Act
    response = client.post(
        "/api/gtd/capture",
        json=payload,
        headers=headers,
    )

    # Assert
    assert response.status_code == 401
```

**Validation:**
- Run: `poetry run pytest tests/integration/test_capture_api.py -v`
- All tests should pass
- Database should contain test tasks after successful capture tests

---

### Step 8: Write E2E Tests for Complete Capture Workflow
**Outcome:** End-to-end workflow validated from authentication to task in database

**Details:**
- Create `tests/e2e/test_capture_workflow.py`
- Test complete flow: user registers → verifies email → logs in → captures task → task in DB
- Test multi-client simulation: same user captures from "web" and "mobile" (different tokens)
- Verify task isolation: User A cannot see User B's tasks

**Code Example:**
```python
# tests/e2e/test_capture_workflow.py
"""End-to-end tests for capture workflow."""

import pytest
from fastapi.testclient import TestClient

from app.models.task import Task, TaskStatus


def test_complete_capture_workflow(client, test_db):
    """Test complete workflow: register → verify → login → capture → verify in DB."""
    # Step 1: Register user
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "gtd_user@example.com",
            "password": "SecurePass123",
        },
    )
    assert register_response.status_code == 201

    # Step 2: Verify email (mock verification token)
    # ... (verification logic)

    # Step 3: Login
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "gtd_user@example.com",
            "password": "SecurePass123",
        },
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Step 4: Capture task
    capture_response = client.post(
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
    task = test_db.query(Task).filter(Task.id == task_data["id"]).first()
    assert task is not None
    assert task.title == "Complete GTD setup"
    assert task.status == TaskStatus.INBOX
    assert str(task.user_id) == login_response.json()["user"]["id"]


def test_multi_client_capture(client, auth_headers_web, auth_headers_mobile):
    """Test capturing from multiple clients (web and mobile)."""
    # Web client capture
    web_response = client.post(
        "/api/gtd/capture",
        json={"title": "Task from web"},
        headers=auth_headers_web,
    )
    assert web_response.status_code == 201

    # Mobile client capture
    mobile_response = client.post(
        "/api/gtd/capture",
        json={"title": "Task from mobile"},
        headers=auth_headers_mobile,
    )
    assert mobile_response.status_code == 201

    # Both tasks should belong to same user
    web_user_id = web_response.json()["user_id"]
    mobile_user_id = mobile_response.json()["user_id"]
    assert web_user_id == mobile_user_id
```

**Validation:**
- Run: `poetry run pytest tests/e2e/test_capture_workflow.py -v`
- Complete workflow test should pass
- Multi-client test should pass

---

### Step 9: Run Full Test Suite and Verify Coverage
**Outcome:** All tests passing with >90% coverage

**Details:**
- Run all tests: `poetry run pytest`
- Check coverage: `poetry run pytest --cov=app --cov-report=term-missing`
- Verify coverage >90% for:
  - `app/services/capture_service.py`
  - `app/api/routers/capture.py`
  - `app/schemas/task.py`
- Fix any failing tests
- Add additional tests if coverage gaps found

**Validation:**
- All tests pass
- Coverage report shows >90% for capture-related files
- No uncovered critical paths

---

### Step 10: Run Code Quality Checks
**Outcome:** Code passes all quality gates (ruff, mypy, formatting)

**Details:**
- Format code: `poetry run ruff format app/ tests/`
- Check linting: `poetry run ruff check app/ tests/`
- Run type checking: `poetry run mypy app/`
- Fix any issues found
- Run pre-commit hooks: `poetry run pre-commit run --all-files`

**Validation:**
- `ruff format` - no changes needed (already formatted)
- `ruff check` - no errors
- `mypy` - no type errors
- `pre-commit` - all hooks pass

---

### Step 11: Manual API Testing
**Outcome:** Endpoint works correctly via manual testing

**Details:**
- Start server: `poetry run uvicorn app.main:app --reload`
- Test via FastAPI docs (http://localhost:8000/docs):
  - Authenticate first (POST /api/auth/login)
  - Use "Authorize" button with token
  - Test POST /api/gtd/capture with valid data
  - Test with invalid data (empty title, too long, etc.)
- Test via curl:
  ```bash
  # Get token
  TOKEN=$(curl -X POST http://localhost:8000/api/auth/login \
    -H "Content-Type: application/json" \
    -d '{"email":"test@example.com","password":"TestPass123"}' \
    | jq -r '.access_token')

  # Capture task
  curl -X POST http://localhost:8000/api/gtd/capture \
    -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"title":"Buy milk","description":"Whole milk, 2 gallons"}'
  ```
- Verify response times <200ms

**Validation:**
- Successful capture returns 201 with task object
- Invalid requests return appropriate error messages
- Auth errors return 401
- Response times consistently <200ms

---

## Test Cases

### Unit Tests

**Test 1: `test_create_task_with_title_only`**
```python
def test_create_task_with_title_only(mock_db, test_user_id):
    # Arrange
    service = CaptureService(mock_db)
    title = "Buy milk"

    # Act
    task = service.create_task(user_id=test_user_id, title=title)

    # Assert
    assert task.title == title
    assert task.description is None
    assert task.status == TaskStatus.INBOX
    assert task.user_id == test_user_id
```

**Test 2: `test_create_task_with_description`**
```python
def test_create_task_with_description(mock_db, test_user_id):
    # Arrange
    service = CaptureService(mock_db)
    title = "Buy milk"
    description = "Whole milk, 2 gallons"

    # Act
    task = service.create_task(
        user_id=test_user_id,
        title=title,
        description=description,
    )

    # Assert
    assert task.title == title
    assert task.description == description
```

**Test 3: `test_task_capture_schema_validates_empty_title`**
```python
def test_task_capture_schema_validates_empty_title():
    # Arrange & Act & Assert
    with pytest.raises(ValueError, match="Title cannot be empty"):
        TaskCapture(title="   ")
```

**Test 4: `test_task_capture_schema_validates_title_length`**
```python
def test_task_capture_schema_validates_title_length():
    # Arrange
    long_title = "a" * 501

    # Act & Assert
    with pytest.raises(ValidationError):
        TaskCapture(title=long_title)
```

**Test 5: `test_task_capture_schema_validates_description_length`**
```python
def test_task_capture_schema_validates_description_length():
    # Arrange
    long_description = "a" * 10001

    # Act & Assert
    with pytest.raises(ValidationError):
        TaskCapture(title="Valid title", description=long_description)
```

**Test 6: `test_create_task_database_error`**
```python
def test_create_task_database_error(mock_db, test_user_id):
    # Arrange
    service = CaptureService(mock_db)
    mock_db.commit.side_effect = SQLAlchemyError("DB error")

    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        service.create_task(user_id=test_user_id, title="Test")

    assert exc_info.value.status_code == 500
    mock_db.rollback.assert_called_once()
```

**Test 7: `test_task_capture_schema_strips_whitespace`**
```python
def test_task_capture_schema_strips_whitespace():
    # Arrange & Act
    task = TaskCapture(title="  Buy milk  ")

    # Assert
    assert task.title == "Buy milk"
```

### Integration Tests

**Test 1: `test_capture_endpoint_success_with_auth`**
```python
def test_capture_endpoint_success_with_auth(client, auth_headers):
    # Arrange
    payload = {"title": "Buy groceries", "description": "Milk, eggs"}

    # Act
    response = client.post("/api/gtd/capture", json=payload, headers=auth_headers)

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Buy groceries"
    assert data["status"] == "INBOX"
```

**Test 2: `test_capture_endpoint_unauthenticated`**
```python
def test_capture_endpoint_unauthenticated(client):
    # Act
    response = client.post("/api/gtd/capture", json={"title": "Test"})

    # Assert
    assert response.status_code == 401
```

**Test 3: `test_capture_endpoint_invalid_token`**
```python
def test_capture_endpoint_invalid_token(client):
    # Arrange
    headers = {"Authorization": "Bearer invalid_token"}

    # Act
    response = client.post("/api/gtd/capture", json={"title": "Test"}, headers=headers)

    # Assert
    assert response.status_code == 401
```

**Test 4: `test_capture_endpoint_validates_title_required`**
```python
def test_capture_endpoint_validates_title_required(client, auth_headers):
    # Act
    response = client.post("/api/gtd/capture", json={}, headers=auth_headers)

    # Assert
    assert response.status_code == 422  # Pydantic validation error
```

**Test 5: `test_capture_endpoint_task_stored_in_database`**
```python
def test_capture_endpoint_task_stored_in_database(client, auth_headers, test_db):
    # Arrange
    payload = {"title": "Database test task"}

    # Act
    response = client.post("/api/gtd/capture", json=payload, headers=auth_headers)
    task_id = response.json()["id"]

    # Assert
    task = test_db.query(Task).filter(Task.id == task_id).first()
    assert task is not None
    assert task.title == "Database test task"
    assert task.status == TaskStatus.INBOX
```

### E2E Tests

**Test 1: `test_complete_capture_workflow`**
```python
def test_complete_capture_workflow(client, test_db):
    # Register → Verify → Login → Capture → Verify in DB
    # (Full workflow as shown in Step 8)
```

**Test 2: `test_multi_client_capture_same_user`**
```python
def test_multi_client_capture_same_user(client):
    # Simulate web and mobile clients capturing tasks
    # Verify both tasks belong to same user
```

### Expected Test Coverage
- Unit test coverage: >90% for CaptureService and schemas
- Integration test coverage: 100% of API endpoint paths (success, validation errors, auth errors)
- E2E test coverage: Complete capture workflow from auth to database
- Critical paths: 100% coverage (task creation, validation, error handling)

---

## Error Handling

### Error Scenario 1: Empty or Whitespace-Only Title
**Trigger:** POST /api/gtd/capture with `title: "   "`
**Error Message:** "Title cannot be empty or whitespace only"
**HTTP Status:** 400 Bad Request
**Recovery:** Pydantic validation catches at request boundary, no database interaction
**User Impact:** User sees clear validation error, can correct and retry immediately

### Error Scenario 2: Title Exceeds 500 Characters
**Trigger:** POST /api/gtd/capture with title length >500
**Error Message:** "String should have at most 500 characters"
**HTTP Status:** 400 Bad Request
**Recovery:** Pydantic validation rejects before service layer
**User Impact:** User sees length limit, can shorten title and retry

### Error Scenario 3: Description Exceeds 10,000 Characters
**Trigger:** POST /api/gtd/capture with description length >10,000
**Error Message:** "String should have at most 10000 characters"
**HTTP Status:** 400 Bad Request
**Recovery:** Pydantic validation rejects before service layer
**User Impact:** User sees length limit, can shorten description or move to separate document

### Error Scenario 4: Missing or Invalid JWT Token
**Trigger:** POST /api/gtd/capture without Authorization header or with invalid token
**Error Message:** "Could not validate credentials"
**HTTP Status:** 401 Unauthorized
**Recovery:** Auth dependency raises HTTPException, no task creation attempted
**User Impact:** User redirected to login, must authenticate to continue

### Error Scenario 5: Email Not Verified
**Trigger:** Authenticated user with `email_verified=False` tries to capture
**Error Message:** "Email not verified"
**HTTP Status:** 401 Unauthorized
**Recovery:** get_current_active_user dependency blocks unverified users
**User Impact:** User prompted to verify email before capturing tasks

### Error Scenario 6: Database Connection Failure
**Trigger:** PostgreSQL connection lost during task creation
**Error Message:** "Failed to create task. Please try again."
**HTTP Status:** 500 Internal Server Error
**Recovery:** SQLAlchemyError caught, transaction rolled back, no partial data
**User Impact:** User sees friendly error, can retry when connection restored

### Error Scenario 7: Database Constraint Violation
**Trigger:** Rare edge case - user_id foreign key constraint violation
**Error Message:** "Failed to create task. Please try again."
**HTTP Status:** 500 Internal Server Error
**Recovery:** SQLAlchemyError caught, transaction rolled back
**User Impact:** User sees error, likely indicates auth session issue (logout/login fixes)

### Logging Requirements
- **Info level:**
  - Successful task capture: `"Task {task_id} captured by user {user_id}"`
  - Endpoint access: FastAPI automatic logging
- **Warning level:**
  - Validation failures (empty title, length violations)
  - Auth failures (invalid token, unverified email)
- **Error level:**
  - Database errors with stack trace
  - Unexpected exceptions during capture

---

## Integration Points

### Integration 1: Authentication System
**Connection Point:** `app/api/dependencies.py:get_current_active_user`
**Data Flow:**
- Router receives request with Authorization header
- Dependency extracts JWT token
- Token validated, user loaded from database
- User object passed to endpoint handler
- User ID used for task.user_id association
**Dependencies:**
- JWT tokens (access tokens from login)
- User model with email_verified field
- Token verification logic
**Error Handling:**
- Invalid token → 401 Unauthorized
- Unverified email → 401 Unauthorized
- User not found → 401 Unauthorized

### Integration 2: Database Session Management
**Connection Point:** `app/api/dependencies.py:get_db`
**Data Flow:**
- Dependency creates SQLAlchemy session from SessionLocal
- Session passed to service layer
- Service uses session for Task ORM operations
- Session committed on success, rolled back on error
- Session closed in finally block
**Dependencies:**
- PostgreSQL connection pool
- SQLAlchemy SessionLocal factory
- Task model registered with Base
**Error Handling:**
- Connection errors → 500 Internal Server Error
- Constraint violations → 500 Internal Server Error
- Rollback on any SQLAlchemyError

### Integration 3: Task Model (ORM)
**Connection Point:** `app/models/task.py:Task`
**Data Flow:**
- CaptureService creates Task instance
- SQLAlchemy maps to tasks table
- Database generates UUID, timestamps
- Relationships with User, Project, Context models
**Dependencies:**
- Task model with all required fields
- TaskStatus enum
- Database table: tasks
- Foreign key to users table
**Error Handling:**
- Model validation errors → 500 (should not occur due to Pydantic validation)
- Foreign key violations → 500

---

## Dependencies

### New Dependencies to Install

None - all required dependencies already in project:
- `fastapi[all]>=0.104.0` ✅ (already installed)
- `sqlalchemy>=2.0` ✅ (already installed)
- `pydantic>=2.0` ✅ (included with FastAPI)
- `pytest` ✅ (already installed)
- `pytest-asyncio` ✅ (already installed)
- `httpx` ✅ (already installed)

### Existing Dependencies to Leverage

- **FastAPI**: Web framework for capture endpoint, automatic OpenAPI docs, dependency injection
- **Pydantic**: Request/response validation, automatic error messages, type safety
- **SQLAlchemy**: ORM for Task model, transaction management, database abstraction
- **pytest**: Test framework for unit, integration, and E2E tests
- **httpx**: HTTP client for integration tests (TestClient)

### Version Constraints
- Python: 3.11+ (per CLAUDE.md)
- FastAPI: 0.104+ (per CLAUDE.md)
- SQLAlchemy: 2.0+ (per CLAUDE.md)
- Pydantic: 2.0+ (per CLAUDE.md)

---

## Effort Estimation

### Implementation Breakdown:

**1. Core Implementation: 3-4 hours**
- Create Pydantic schemas (TaskCapture, TaskResponse): 0.5 hour
  - Define fields with validation
  - Add field_validator for title
  - Test schemas in isolation
- Create CaptureService: 1 hour
  - Implement create_task method
  - Add error handling (SQLAlchemyError)
  - Database transaction management
- Create capture router: 1 hour
  - Define endpoint with dependencies
  - Wire up service layer
  - Add docstrings
- Register router in main.py: 0.5 hour
  - Import and include router
  - Test endpoint availability
  - Verify OpenAPI docs

**2. Testing: 4-5 hours**
- Unit tests for CaptureService: 1.5 hours
  - 7 test cases (valid capture, edge cases, errors)
  - Mock database session
  - Verify business logic
- Integration tests for API endpoint: 2 hours
  - 8 test cases (auth, validation, success)
  - Test database setup
  - Auth token fixtures
- E2E tests for complete workflow: 1 hour
  - 2 test cases (complete flow, multi-client)
  - Full authentication flow
  - Database verification
- Test coverage verification: 0.5 hour
  - Run coverage report
  - Identify gaps
  - Add missing tests

**3. Code Quality: 1 hour**
- Run ruff format: 0.25 hour
- Fix ruff check issues: 0.25 hour
- Run mypy type checking: 0.25 hour
- Pre-commit hooks: 0.25 hour

**4. Manual Testing & Documentation: 1 hour**
- Manual API testing via FastAPI docs: 0.5 hour
- Test with curl: 0.25 hour
- Update comments/docstrings: 0.25 hour

**5. Code Review Preparation: 1 hour**
- Self-review all changes
- Verify all acceptance criteria met
- Prepare PR description

**Total Estimate: 10-11 hours**

**Confidence Level: High (±10%)**

**Key Assumptions:**
1. Task model already fully functional (no ORM issues)
2. Auth system works correctly (get_current_active_user dependency ready)
3. Database migrations already run (tasks table exists)
4. Test infrastructure set up (fixtures, test database)
5. Developer familiar with FastAPI, Pydantic, SQLAlchemy patterns
6. No integration issues with existing auth system
7. Standard development environment (no tooling setup needed)

**Risks to Estimate:**
- If auth integration has issues: +1-2 hours (debugging JWT token flow)
- If Task model needs modifications: +2-3 hours (migration + testing)
- If test database setup is complex: +1-2 hours (fixture configuration)
- If Pydantic validation edge cases arise: +1 hour (additional validators)
- If performance optimization needed: +2-3 hours (query optimization, caching)

**Optimization Opportunities:**
- If schemas already partially exist: -0.5 hour
- If similar service exists to reference: -0.5 hour
- If test fixtures well-established: -1 hour

---

## Definition of Done

- ✅ All implementation steps completed (Steps 1-11)
- ✅ TaskCapture and TaskResponse schemas created with validation
- ✅ CaptureService implements create_task with error handling
- ✅ POST /api/gtd/capture endpoint functional and documented
- ✅ Capture router registered in main application
- ✅ All test cases pass (unit, integration, E2E)
- ✅ Test coverage ≥90% for capture-related code
- ✅ Code formatted with ruff format (88 char line length)
- ✅ No linting errors (ruff check passes)
- ✅ No type errors (mypy passes)
- ✅ Pre-commit hooks pass
- ✅ Manual API testing successful (<200ms response time)
- ✅ API documentation auto-generated in FastAPI docs
- ✅ All acceptance criteria from spec.yaml verified:
  - ✅ Authenticated users can capture via POST /api/gtd/capture
  - ✅ Title required (1-500 chars), description optional (max 10k chars)
  - ✅ Tasks created with status=INBOX and correct user_id
  - ✅ Returns complete task object (201 Created)
  - ✅ Validation errors return 400 with clear messages
  - ✅ Unauthenticated requests return 401
  - ✅ Database failures return 500 with friendly message
  - ✅ Response time <200ms for 95% of requests
  - ✅ Works for all client types (web, mobile, CLI)
  - ✅ No invalid data in database (validation enforced)
- ✅ Code reviewed and approved
- ✅ No console errors or warnings
- ✅ Ready for deployment to staging

---

*Generated by CDD Framework /plan command - Planner persona*
*Spec: specs/tickets/feature-capture/spec.yaml*

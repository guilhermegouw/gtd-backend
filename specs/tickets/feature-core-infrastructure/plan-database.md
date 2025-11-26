# Implementation Plan: Database Foundation & Models

**Generated:** 2025-11-17
**Spec:** `specs/tickets/feature-core-infrastructure/spec.yaml`
**Ticket Type:** Feature - Database Infrastructure
**Estimated Effort:** 18-22 hours
**Part:** 1 of 2 (Database layer, Alembic, all models)

---

## Executive Summary

This plan establishes the complete database foundation for the Zen GTD API, including SQLAlchemy base setup, Alembic migrations, and all 7 database models required for the authentication and GTD workflow systems. This creates a stable schema that won't require changes in future phases.

**Key Deliverables:**
- SQLAlchemy base and session factory configured
- Alembic initialized and configured for migrations
- 7 complete database models: User, Task, Project, Context, EmailVerificationToken, PasswordResetToken, RefreshToken
- Initial migration creating all tables with proper indexes and constraints
- Model validation tests ensuring schema integrity

---

## Technical Decisions

### Decision 1: Complete Schema from Start
**Choice:** Implement all 7 models with complete fields in Phase 1, even if some fields aren't used until later phases
**Rationale:** Avoids schema migrations and breaking changes in future phases. The Task model includes all GTD fields (project_id, context_id, due_date, etc.) even though they won't be used until Phase 3. Project and Context models are minimal but present.
**Alternatives Considered:**
- Minimal models now, expand later → Rejected: Requires migration in Phase 3, risk of data migration issues
- Only User and auth token models → Rejected: Would need to add Task/Project/Context later with migrations

### Decision 2: UUID Primary Keys
**Choice:** Use UUID for all primary keys instead of auto-incrementing integers
**Rationale:** Better for distributed systems, prevents ID enumeration attacks, no collisions when merging data, aligns with security best practices
**Alternatives Considered:**
- Integer IDs → Rejected: Predictable, enumerable, security concern
- Composite keys → Rejected: Unnecessary complexity

### Decision 3: Synchronous SQLAlchemy
**Choice:** Use synchronous SQLAlchemy with psycopg2-binary (not async)
**Rationale:** Per CLAUDE.md specification - simpler for initial implementation, can migrate to async later if performance requires. Reduces complexity in Phase 1.
**Alternatives Considered:**
- AsyncPG + async SQLAlchemy → Rejected: More complexity, not needed for initial load requirements

### Decision 4: Timestamp Management
**Choice:** Use `created_at` and `updated_at` timestamps on all models with automatic updates
**Rationale:** Audit trail, debugging, data lineage tracking. SQLAlchemy `onupdate` handles automatic `updated_at`.
**Alternatives Considered:**
- No timestamps → Rejected: Loses valuable audit data
- Manual timestamp management → Rejected: Error-prone, inconsistent

### Decision 5: Cascade Deletion Strategy
**Choice:** Use `CASCADE` for token models (delete tokens when user deleted), `SET NULL` for Task foreign keys
**Rationale:**
- Tokens are ephemeral: When user is deleted, tokens should be deleted
- Tasks should preserve data: If Project deleted, keep tasks but set project_id to NULL
**Alternatives Considered:**
- Restrict all deletes → Rejected: Makes cleanup difficult
- Cascade everything → Rejected: Accidental data loss risk

---

## File Structure

### New Files to Create

1. **`app/db/base.py`**
   - Purpose: SQLAlchemy declarative base and session factory
   - Key components:
     - `Base` - SQLAlchemy declarative base class
     - `get_db()` - Database session factory/dependency
     - `init_db()` - Database initialization function

2. **`app/models/user.py`**
   - Purpose: User authentication model
   - Key components: User class with auth fields, relationships

3. **`app/models/task.py`**
   - Purpose: GTD task model with complete schema
   - Key components: Task class, TaskStatus enum

4. **`app/models/project.py`**
   - Purpose: GTD project model (minimal for Phase 1)
   - Key components: Project class

5. **`app/models/context.py`**
   - Purpose: GTD context model (minimal for Phase 1)
   - Key components: Context class

6. **`app/models/email_verification_token.py`**
   - Purpose: Email verification tokens
   - Key components: EmailVerificationToken class

7. **`app/models/password_reset_token.py`**
   - Purpose: Password reset tokens
   - Key components: PasswordResetToken class

8. **`app/models/refresh_token.py`**
   - Purpose: JWT refresh tokens storage
   - Key components: RefreshToken class

9. **`alembic/env.py`**
   - Purpose: Alembic migration environment configuration
   - Key components: Migration environment setup, target metadata

10. **`alembic/versions/001_initial_schema.py`**
    - Purpose: Initial migration creating all tables
    - Key components: Upgrade and downgrade functions

### Existing Files to Modify

1. **`app/models/__init__.py`**
   - Changes: Export all model classes
   - Purpose: Central import point for models

2. **`app/core/config.py`**
   - Changes: Add database-related settings if not present
   - Location: Settings class

3. **`alembic.ini`**
   - Changes: Configure SQLAlchemy URL and migration settings
   - Location: Root of alembic directory

### Files to Reference for Patterns

None - This is foundational infrastructure with no existing patterns to follow in the current codebase.

---

## Data Models & Schema

### Database Schema

```sql
-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NULL,  -- NULL for Google OAuth users
    google_id VARCHAR(255) NULL UNIQUE,  -- NULL for email/password users
    email_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_google_id ON users(google_id) WHERE google_id IS NOT NULL;

-- Tasks table (complete GTD schema)
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    description TEXT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'INBOX',
    project_id UUID NULL REFERENCES projects(id) ON DELETE SET NULL,
    context_id UUID NULL REFERENCES contexts(id) ON DELETE SET NULL,
    due_date DATE NULL,
    priority INTEGER NULL,
    is_actionable BOOLEAN NULL,
    is_multi_step BOOLEAN NULL,
    completed_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_project_id ON tasks(project_id) WHERE project_id IS NOT NULL;
CREATE INDEX idx_tasks_context_id ON tasks(context_id) WHERE context_id IS NOT NULL;
CREATE INDEX idx_tasks_due_date ON tasks(due_date) WHERE due_date IS NOT NULL;

-- Projects table
CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_projects_user_id ON projects(user_id);

-- Contexts table
CREATE TABLE contexts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_contexts_user_id ON contexts(user_id);

-- Email verification tokens
CREATE TABLE email_verification_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    token VARCHAR(255) NOT NULL UNIQUE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_email_verification_tokens_token ON email_verification_tokens(token);
CREATE INDEX idx_email_verification_tokens_user_id ON email_verification_tokens(user_id);

-- Password reset tokens
CREATE TABLE password_reset_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    token VARCHAR(255) NOT NULL UNIQUE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_password_reset_tokens_token ON password_reset_tokens(token);
CREATE INDEX idx_password_reset_tokens_user_id ON password_reset_tokens(user_id);

-- Refresh tokens
CREATE TABLE refresh_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    token VARCHAR(500) NOT NULL UNIQUE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    expires_at TIMESTAMP NOT NULL,
    revoked BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_refresh_tokens_token ON refresh_tokens(token);
CREATE INDEX idx_refresh_tokens_user_id ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_revoked ON refresh_tokens(revoked) WHERE revoked = FALSE;
```

### SQLAlchemy Models

All models follow these conventions from CLAUDE.md:
- PascalCase class names
- snake_case column names
- Type hints on all fields
- Docstrings on classes
- Relationships defined with type hints

---

## Implementation Steps

### Step 1: Create SQLAlchemy Base and Session Factory

**Outcome:** Database connection and session management configured

**Details:**
- Create `app/db/base.py` with SQLAlchemy declarative base
- Implement session factory using `sessionmaker`
- Create `get_db()` generator for FastAPI dependency injection
- Import database URL from settings

**Code Example:**

```python
"""Database base configuration and session management."""

from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

# Create SQLAlchemy engine
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,  # Verify connections before using
    pool_size=10,
    max_overflow=20,
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Create declarative base
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency for FastAPI.

    Yields:
        Database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Initialize database by creating all tables."""
    Base.metadata.create_all(bind=engine)
```

**Validation:**
- File exists at `app/db/base.py`
- Can import `Base`, `get_db`, `SessionLocal` without errors
- Mypy passes type checking

---

### Step 2: Initialize Alembic

**Outcome:** Alembic configured and ready for migrations

**Details:**
- Run `alembic init alembic` to create migration structure
- Edit `alembic.ini` to point to correct database URL
- Configure `alembic/env.py` to import Base and all models
- Set target_metadata to Base.metadata

**Code Example:**

```bash
# Initialize Alembic
poetry run alembic init alembic
```

**Edit `alembic/env.py`:**

```python
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context
from app.core.config import settings
from app.db.base import Base

# Import all models so Alembic can detect them
from app.models.user import User  # noqa: F401
from app.models.task import Task  # noqa: F401
from app.models.project import Project  # noqa: F401
from app.models.context import Context  # noqa: F401
from app.models.email_verification_token import EmailVerificationToken  # noqa: F401
from app.models.password_reset_token import PasswordResetToken  # noqa: F401
from app.models.refresh_token import RefreshToken  # noqa: F401

# this is the Alembic Config object
config = context.config

# Set SQLAlchemy URL from settings
config.set_main_option("sqlalchemy.url", settings.database_url)

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set target metadata for autogenerate
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

**Validation:**
- `alembic/` directory exists with proper structure
- `alembic check` runs without errors
- Can run `alembic current` successfully

---

### Step 3: Create User Model

**Outcome:** User model with all authentication fields

**Details:**
- Create `app/models/user.py` with User class
- Define all fields: id, email, hashed_password, google_id, email_verified, timestamps
- Add relationships to tasks and all token models
- Add unique constraint on email
- Add indexes on email and google_id

**Code Example:**

```python
"""User model for authentication."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, Column, DateTime, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class User(Base):
    """User model for authentication and authorization."""

    __tablename__ = "users"

    id: uuid.UUID = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    email: str = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    hashed_password: Optional[str] = Column(
        String(255),
        nullable=True,  # NULL for Google OAuth users
    )
    google_id: Optional[str] = Column(
        String(255),
        unique=True,
        nullable=True,  # NULL for email/password users
        index=True,
    )
    email_verified: bool = Column(
        Boolean,
        default=False,
        nullable=False,
    )
    created_at: datetime = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )
    updated_at: datetime = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # Relationships
    tasks = relationship(
        "Task",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    projects = relationship(
        "Project",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    contexts = relationship(
        "Context",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    email_verification_tokens = relationship(
        "EmailVerificationToken",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    password_reset_tokens = relationship(
        "PasswordResetToken",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    refresh_tokens = relationship(
        "RefreshToken",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email})>"
```

**Validation:**
- Can import User class
- Mypy type checking passes
- All fields are typed correctly

---

### Step 4: Create Task Model with Complete GTD Schema

**Outcome:** Task model with all fields needed for Phases 2-7

**Details:**
- Create `app/models/task.py` with Task class and TaskStatus enum
- Define all fields including future-use fields (project_id, context_id, due_date, etc.)
- Add foreign keys to User, Project, Context
- Add indexes on user_id, status, project_id, context_id
- Add relationship back to User

**Code Example:**

```python
"""Task model for GTD workflow."""

import enum
import uuid
from datetime import date, datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class TaskStatus(str, enum.Enum):
    """Task status enum for GTD workflow."""

    INBOX = "INBOX"
    NEXT_ACTION = "NEXT_ACTION"
    WAITING = "WAITING"
    SOMEDAY_MAYBE = "SOMEDAY_MAYBE"
    COMPLETED = "COMPLETED"


class Task(Base):
    """Task model for GTD system."""

    __tablename__ = "tasks"

    id: uuid.UUID = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: uuid.UUID = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: str = Column(
        String(500),
        nullable=False,
    )
    description: Optional[str] = Column(
        Text,
        nullable=True,
    )
    status: TaskStatus = Column(
        Enum(TaskStatus),
        default=TaskStatus.INBOX,
        nullable=False,
        index=True,
    )

    # Future-use fields (Phase 3+)
    project_id: Optional[uuid.UUID] = Column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    context_id: Optional[uuid.UUID] = Column(
        UUID(as_uuid=True),
        ForeignKey("contexts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    due_date: Optional[date] = Column(
        Date,
        nullable=True,
        index=True,
    )
    priority: Optional[int] = Column(
        Integer,
        nullable=True,
    )
    is_actionable: Optional[bool] = Column(
        Boolean,
        nullable=True,
    )
    is_multi_step: Optional[bool] = Column(
        Boolean,
        nullable=True,
    )
    completed_at: Optional[datetime] = Column(
        DateTime,
        nullable=True,
    )

    # Timestamps
    created_at: datetime = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )
    updated_at: datetime = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="tasks")
    project = relationship("Project", back_populates="tasks")
    context = relationship("Context", back_populates="tasks")

    def __repr__(self) -> str:
        return f"<Task(id={self.id}, title={self.title}, status={self.status})>"
```

**Validation:**
- Can import Task and TaskStatus
- All enum values accessible
- Mypy passes

---

### Step 5: Create Project and Context Models

**Outcome:** Minimal Project and Context models for foreign key integrity

**Details:**
- Create `app/models/project.py` with Project class
- Create `app/models/context.py` with Context class
- Both are minimal: id, user_id, name, timestamps
- Add relationships to User and Task
- Add indexes on user_id

**Code Example for Project:**

```python
"""Project model for GTD workflow."""

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class Project(Base):
    """Project model for grouping related tasks."""

    __tablename__ = "projects"

    id: uuid.UUID = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: uuid.UUID = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: str = Column(
        String(255),
        nullable=False,
    )
    created_at: datetime = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )
    updated_at: datetime = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="projects")
    tasks = relationship("Task", back_populates="project")

    def __repr__(self) -> str:
        return f"<Project(id={self.id}, name={self.name})>"
```

**Code Example for Context:**

```python
"""Context model for GTD workflow."""

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class Context(Base):
    """Context model for task categorization."""

    __tablename__ = "contexts"

    id: uuid.UUID = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: uuid.UUID = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: str = Column(
        String(255),
        nullable=False,
    )
    created_at: datetime = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )
    updated_at: datetime = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="contexts")
    tasks = relationship("Task", back_populates="context")

    def __repr__(self) -> str:
        return f"<Context(id={self.id}, name={self.name})>"
```

**Validation:**
- Both models can be imported
- Mypy passes
- Relationships are bidirectional

---

### Step 6: Create Token Models

**Outcome:** Three token models for authentication flows

**Details:**
- Create `app/models/email_verification_token.py`
- Create `app/models/password_reset_token.py`
- Create `app/models/refresh_token.py`
- All have: id, token (unique), user_id (FK), expires_at, created_at
- RefreshToken additionally has `revoked` boolean
- All cascade delete with user

**Code Example for EmailVerificationToken:**

```python
"""Email verification token model."""

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class EmailVerificationToken(Base):
    """Token for email verification."""

    __tablename__ = "email_verification_tokens"

    id: uuid.UUID = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    token: str = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    user_id: uuid.UUID = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    expires_at: datetime = Column(
        DateTime,
        nullable=False,
    )
    created_at: datetime = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="email_verification_tokens")

    def __repr__(self) -> str:
        return f"<EmailVerificationToken(id={self.id}, user_id={self.user_id})>"
```

**Code Example for PasswordResetToken:**

```python
"""Password reset token model."""

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class PasswordResetToken(Base):
    """Token for password reset."""

    __tablename__ = "password_reset_tokens"

    id: uuid.UUID = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    token: str = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    user_id: uuid.UUID = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    expires_at: datetime = Column(
        DateTime,
        nullable=False,
    )
    created_at: datetime = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="password_reset_tokens")

    def __repr__(self) -> str:
        return f"<PasswordResetToken(id={self.id}, user_id={self.user_id})>"
```

**Code Example for RefreshToken:**

```python
"""Refresh token model for JWT authentication."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class RefreshToken(Base):
    """Refresh token for JWT authentication."""

    __tablename__ = "refresh_tokens"

    id: uuid.UUID = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    token: str = Column(
        String(500),
        unique=True,
        nullable=False,
        index=True,
    )
    user_id: uuid.UUID = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    expires_at: datetime = Column(
        DateTime,
        nullable=False,
    )
    revoked: bool = Column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
    )
    created_at: datetime = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="refresh_tokens")

    def __repr__(self) -> str:
        return f"<RefreshToken(id={self.id}, user_id={self.user_id}, revoked={self.revoked})>"
```

**Validation:**
- All three token models can be imported
- Mypy passes for all
- Relationships work bidirectionally

---

### Step 7: Update Models __init__.py

**Outcome:** Central import point for all models

**Details:**
- Edit `app/models/__init__.py` to export all models
- This allows `from app.models import User, Task` etc.
- Also ensures Alembic can discover all models

**Code Example:**

```python
"""Models package - exports all database models."""

from app.models.context import Context
from app.models.email_verification_token import EmailVerificationToken
from app.models.password_reset_token import PasswordResetToken
from app.models.project import Project
from app.models.refresh_token import RefreshToken
from app.models.task import Task, TaskStatus
from app.models.user import User

__all__ = [
    "User",
    "Task",
    "TaskStatus",
    "Project",
    "Context",
    "EmailVerificationToken",
    "PasswordResetToken",
    "RefreshToken",
]
```

**Validation:**
- `from app.models import User, Task` works
- No circular import errors
- Mypy passes

---

### Step 8: Create Initial Alembic Migration

**Outcome:** Migration script that creates all tables

**Details:**
- Run `alembic revision --autogenerate -m "Initial schema"`
- Review generated migration
- Ensure all tables, indexes, foreign keys are present
- Test upgrade and downgrade

**Code Example:**

```bash
# Generate migration
poetry run alembic revision --autogenerate -m "Initial schema - users, tasks, projects, contexts, tokens"

# Review the generated file in alembic/versions/

# Test upgrade
poetry run alembic upgrade head

# Verify tables exist
psql $DATABASE_URL -c "\dt"

# Test downgrade
poetry run alembic downgrade -1

# Upgrade again for dev
poetry run alembic upgrade head
```

**Expected Migration Content:**

The autogenerated migration should create:
- 7 tables: users, tasks, projects, contexts, email_verification_tokens, password_reset_tokens, refresh_tokens
- All indexes listed in schema
- All foreign key constraints
- Enum type for TaskStatus

**Validation:**
- Migration file exists in `alembic/versions/`
- `alembic upgrade head` succeeds
- All 7 tables exist in database
- `alembic downgrade base` removes all tables
- `alembic upgrade head` works again

---

## Test Cases

### Model Validation Tests

**Test File:** `tests/test_models/test_user.py`

```python
"""Tests for User model."""

import uuid

import pytest
from sqlalchemy.exc import IntegrityError

from app.models import User


def test_create_user_with_email_password(db_session):
    """Test creating user with email and password."""
    # Arrange
    user = User(
        email="test@example.com",
        hashed_password="hashed_password_here",
        email_verified=False,
    )

    # Act
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    # Assert
    assert user.id is not None
    assert isinstance(user.id, uuid.UUID)
    assert user.email == "test@example.com"
    assert user.hashed_password == "hashed_password_here"
    assert user.google_id is None
    assert user.email_verified is False
    assert user.created_at is not None
    assert user.updated_at is not None


def test_create_user_with_google_oauth(db_session):
    """Test creating user with Google OAuth."""
    # Arrange
    user = User(
        email="google@example.com",
        google_id="google_123456",
        email_verified=True,
    )

    # Act
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    # Assert
    assert user.id is not None
    assert user.email == "google@example.com"
    assert user.hashed_password is None
    assert user.google_id == "google_123456"
    assert user.email_verified is True


def test_user_email_unique_constraint(db_session):
    """Test that email must be unique."""
    # Arrange
    user1 = User(email="duplicate@example.com", hashed_password="pass1")
    user2 = User(email="duplicate@example.com", hashed_password="pass2")

    # Act
    db_session.add(user1)
    db_session.commit()

    db_session.add(user2)

    # Assert
    with pytest.raises(IntegrityError):
        db_session.commit()


def test_user_relationships_cascade_delete(db_session):
    """Test that deleting user cascades to related entities."""
    # Arrange
    from app.models import Task, Project

    user = User(email="cascade@example.com", hashed_password="pass")
    db_session.add(user)
    db_session.commit()

    task = Task(user_id=user.id, title="Test Task")
    project = Project(user_id=user.id, name="Test Project")
    db_session.add_all([task, project])
    db_session.commit()

    # Act
    db_session.delete(user)
    db_session.commit()

    # Assert
    assert db_session.query(Task).filter_by(user_id=user.id).count() == 0
    assert db_session.query(Project).filter_by(user_id=user.id).count() == 0
```

**Test File:** `tests/test_models/test_task.py`

```python
"""Tests for Task model."""

import uuid
from datetime import date

from app.models import Task, TaskStatus, User


def test_create_task_minimal(db_session):
    """Test creating task with minimal required fields."""
    # Arrange
    user = User(email="task@example.com", hashed_password="pass")
    db_session.add(user)
    db_session.commit()

    task = Task(
        user_id=user.id,
        title="Test Task",
    )

    # Act
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    # Assert
    assert task.id is not None
    assert isinstance(task.id, uuid.UUID)
    assert task.user_id == user.id
    assert task.title == "Test Task"
    assert task.status == TaskStatus.INBOX
    assert task.description is None
    assert task.project_id is None
    assert task.context_id is None
    assert task.due_date is None
    assert task.created_at is not None


def test_create_task_complete_schema(db_session):
    """Test creating task with all GTD fields."""
    # Arrange
    from app.models import Project, Context

    user = User(email="complete@example.com", hashed_password="pass")
    project = Project(user_id=user.id, name="Test Project")
    context = Context(user_id=user.id, name="Test Context")

    db_session.add_all([user, project, context])
    db_session.commit()

    task = Task(
        user_id=user.id,
        title="Complete Task",
        description="Full description",
        status=TaskStatus.NEXT_ACTION,
        project_id=project.id,
        context_id=context.id,
        due_date=date(2025, 12, 31),
        priority=1,
        is_actionable=True,
        is_multi_step=False,
    )

    # Act
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    # Assert
    assert task.title == "Complete Task"
    assert task.status == TaskStatus.NEXT_ACTION
    assert task.project_id == project.id
    assert task.context_id == context.id
    assert task.due_date == date(2025, 12, 31)
    assert task.priority == 1
    assert task.is_actionable is True


def test_task_status_enum_values(db_session):
    """Test all TaskStatus enum values work."""
    # Arrange
    user = User(email="enum@example.com", hashed_password="pass")
    db_session.add(user)
    db_session.commit()

    statuses = [
        TaskStatus.INBOX,
        TaskStatus.NEXT_ACTION,
        TaskStatus.WAITING,
        TaskStatus.SOMEDAY_MAYBE,
        TaskStatus.COMPLETED,
    ]

    # Act & Assert
    for status in statuses:
        task = Task(user_id=user.id, title=f"Task {status}", status=status)
        db_session.add(task)
        db_session.commit()
        db_session.refresh(task)
        assert task.status == status


def test_task_project_set_null_on_delete(db_session):
    """Test that task.project_id becomes NULL when project deleted."""
    # Arrange
    from app.models import Project

    user = User(email="setnull@example.com", hashed_password="pass")
    project = Project(user_id=user.id, name="Temporary Project")
    db_session.add_all([user, project])
    db_session.commit()

    task = Task(user_id=user.id, title="Task", project_id=project.id)
    db_session.add(task)
    db_session.commit()

    # Act
    db_session.delete(project)
    db_session.commit()
    db_session.refresh(task)

    # Assert
    assert task.project_id is None  # Should be SET NULL, not deleted
```

**Test File:** `tests/test_models/test_tokens.py`

```python
"""Tests for token models."""

from datetime import datetime, timedelta

from app.models import (
    EmailVerificationToken,
    PasswordResetToken,
    RefreshToken,
    User,
)


def test_create_email_verification_token(db_session):
    """Test creating email verification token."""
    # Arrange
    user = User(email="verify@example.com", hashed_password="pass")
    db_session.add(user)
    db_session.commit()

    token = EmailVerificationToken(
        user_id=user.id,
        token="verification_token_123",
        expires_at=datetime.utcnow() + timedelta(hours=1),
    )

    # Act
    db_session.add(token)
    db_session.commit()
    db_session.refresh(token)

    # Assert
    assert token.id is not None
    assert token.user_id == user.id
    assert token.token == "verification_token_123"
    assert token.expires_at > datetime.utcnow()


def test_token_cascade_delete_with_user(db_session):
    """Test that tokens are deleted when user is deleted."""
    # Arrange
    user = User(email="cascade@example.com", hashed_password="pass")
    db_session.add(user)
    db_session.commit()

    email_token = EmailVerificationToken(
        user_id=user.id,
        token="email_123",
        expires_at=datetime.utcnow() + timedelta(hours=1),
    )
    reset_token = PasswordResetToken(
        user_id=user.id,
        token="reset_123",
        expires_at=datetime.utcnow() + timedelta(hours=1),
    )
    refresh_token = RefreshToken(
        user_id=user.id,
        token="refresh_123",
        expires_at=datetime.utcnow() + timedelta(days=30),
    )

    db_session.add_all([email_token, reset_token, refresh_token])
    db_session.commit()

    # Act
    db_session.delete(user)
    db_session.commit()

    # Assert
    assert db_session.query(EmailVerificationToken).filter_by(user_id=user.id).count() == 0
    assert db_session.query(PasswordResetToken).filter_by(user_id=user.id).count() == 0
    assert db_session.query(RefreshToken).filter_by(user_id=user.id).count() == 0


def test_refresh_token_revoked_flag(db_session):
    """Test refresh token revocation."""
    # Arrange
    user = User(email="revoke@example.com", hashed_password="pass")
    db_session.add(user)
    db_session.commit()

    token = RefreshToken(
        user_id=user.id,
        token="refresh_token_456",
        expires_at=datetime.utcnow() + timedelta(days=30),
        revoked=False,
    )
    db_session.add(token)
    db_session.commit()

    # Act
    token.revoked = True
    db_session.commit()
    db_session.refresh(token)

    # Assert
    assert token.revoked is True
```

### Expected Test Coverage

- **User model:** 100% coverage
- **Task model:** 100% coverage (all fields, enum values, relationships)
- **Project/Context models:** 100% coverage
- **Token models:** 100% coverage (all three types, cascade deletes, revocation)
- **Relationships:** All bidirectional relationships tested
- **Constraints:** Unique constraints, foreign keys, cascades tested

---

## Integration Points

### Integration 1: Alembic Migrations
**Connection Point:** Alembic reads Base.metadata to generate migrations
**Data Flow:** Models → Base.metadata → Alembic autogenerate → Migration script → Database
**Dependencies:** All models must be imported in `alembic/env.py`
**Error Handling:** If model not imported, Alembic won't detect table changes

### Integration 2: FastAPI Dependency Injection
**Connection Point:** `get_db()` generator provides session to route handlers
**Data Flow:** Request → Dependency → SessionLocal() → Handler → db.close()
**Dependencies:** Database connection must be established before first request
**Error Handling:** Session closes even if exception occurs (try/finally)

### Integration 3: Future Authentication Service
**Connection Point:** Auth service (plan-auth.md) will use these models for user management
**Data Flow:** Auth endpoints → Auth service → User/Token models → Database
**Dependencies:** Models must exist before auth service can be implemented
**Error Handling:** Auth service handles database errors and returns appropriate HTTP responses

---

## Dependencies

### New Dependencies to Install

```bash
# Already in pyproject.toml (verify versions)
sqlalchemy>=2.0
alembic>=1.12
psycopg2-binary
```

**Installation:**
```bash
# If not present, add:
poetry add "sqlalchemy>=2.0" "alembic>=1.12" psycopg2-binary
```

### Existing Dependencies to Leverage
- **pydantic**: Used for config settings (database_url)
- **python-dotenv**: Used for loading .env file

### Version Constraints
- Python: 3.11+
- SQLAlchemy: 2.0+ (modern API, better type hints)
- Alembic: 1.12+ (latest migration features)
- PostgreSQL: 15+ (gen_random_uuid() function)

---

## Effort Estimation

| Activity                          | Estimated Time | Assumptions |
|-----------------------------------|----------------|-------------|
| SQLAlchemy base setup             | 1 hour         | Familiar with SQLAlchemy 2.0 |
| Alembic initialization            | 1 hour         | Standard Alembic setup |
| User model                        | 2 hours        | Includes relationships |
| Task model (complete schema)      | 3 hours        | Complex with many fields, enum |
| Project & Context models          | 1 hour         | Simple models |
| Token models (3 models)           | 2 hours        | Similar structure |
| Models __init__.py                | 0.5 hours      | Simple exports |
| Initial migration creation/test   | 2 hours        | Includes testing up/down |
| **Implementation Total**          | **12.5 hours** | |
| Unit tests (model validation)     | 4 hours        | 7 models × various tests |
| Integration tests (relationships) | 2 hours        | Cascade, foreign keys |
| Migration tests                   | 1 hour         | Up/down testing |
| **Testing Total**                 | **7 hours**    | |
| Documentation (docstrings)        | 1 hour         | Model docstrings |
| **Total**                         | **20.5 hours** | **~3 days** |

**Key Assumptions:**
1. Developer is familiar with SQLAlchemy 2.0 API and type hints
2. PostgreSQL database is already running (Phase 0)
3. No major issues with Alembic autogenerate
4. Test fixtures for database sessions are created once and reused

**Risks to Estimate:**
- Alembic migration issues: Could add 2-3 hours
- Complex relationship issues: Could add 2-4 hours
- Type hinting errors with mypy: Could add 1-2 hours

---

## Definition of Done

- ✅ SQLAlchemy base and session factory created
- ✅ Alembic initialized and configured
- ✅ All 7 models created with complete schema
- ✅ All relationships bidirectional and working
- ✅ Initial migration created and tested (up/down)
- ✅ All tables exist in database with correct schema
- ✅ All indexes created
- ✅ All foreign key constraints working
- ✅ All unique constraints enforced
- ✅ Cascade delete behaviors working as specified
- ✅ All model tests passing (>90% coverage)
- ✅ Mypy type checking passes (strict mode)
- ✅ Ruff linting passes
- ✅ Code formatted with ruff
- ✅ Models __init__.py exports all models
- ✅ Can import and use all models without errors
- ✅ Documentation (docstrings) complete

---

*Generated by CDD Framework /plan command - Planner persona*
*Spec: specs/tickets/feature-core-infrastructure/spec.yaml*
*Part 1 of 2: Database Foundation*
*Next: plan-auth.md for authentication implementation*

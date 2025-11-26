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
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.db.types import GUID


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
        GUID,
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: uuid.UUID = Column(
        GUID,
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
        GUID,
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    context_id: Optional[uuid.UUID] = Column(
        GUID,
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

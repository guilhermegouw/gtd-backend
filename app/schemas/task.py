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

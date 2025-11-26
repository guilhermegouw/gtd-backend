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

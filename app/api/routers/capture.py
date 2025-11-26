"""API endpoints for GTD capture workflow."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user, get_db
from app.models import User
from app.schemas.task import TaskCapture, TaskResponse
from app.services.capture_service import CaptureService

router = APIRouter(prefix="/api/gtd", tags=["GTD - Capture"])


@router.post(
    "/capture", response_model=TaskResponse, status_code=status.HTTP_201_CREATED
)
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
    return TaskResponse.model_validate(task)

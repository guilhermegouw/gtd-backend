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

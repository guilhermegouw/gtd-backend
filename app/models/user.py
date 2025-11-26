"""User model for authentication."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, Column, DateTime, String
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.db.types import GUID


class User(Base):
    """User model for authentication and authorization."""

    __tablename__ = "users"

    id: uuid.UUID = Column(
        GUID,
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

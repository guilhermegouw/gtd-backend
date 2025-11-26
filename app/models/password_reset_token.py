"""Password reset token model."""

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.db.types import GUID


class PasswordResetToken(Base):
    """Token for password reset."""

    __tablename__ = "password_reset_tokens"

    id: uuid.UUID = Column(
        GUID,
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
        GUID,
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

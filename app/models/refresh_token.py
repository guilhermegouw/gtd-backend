"""Refresh token model for JWT authentication."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.db.types import GUID


class RefreshToken(Base):
    """Refresh token for JWT authentication."""

    __tablename__ = "refresh_tokens"

    id: uuid.UUID = Column(
        GUID,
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
        GUID,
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
        return (
            f"<RefreshToken(id={self.id}, "
            f"user_id={self.user_id}, revoked={self.revoked})>"
        )

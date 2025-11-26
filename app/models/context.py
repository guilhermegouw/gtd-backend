"""Context model for GTD workflow."""

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.db.types import GUID


class Context(Base):
    """Context model for task categorization."""

    __tablename__ = "contexts"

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

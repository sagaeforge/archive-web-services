from sqlalchemy import Column, String, Boolean, Float, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from uuid_extensions import uuid7

from app.infrastructure.db import Base


class File(Base):
    __tablename__ = "files"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid7)
    name = Column(String, nullable=False)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    author_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)


    def __repr__(self):
        return f"<File(id={self.id}, name='{self.name}')>"


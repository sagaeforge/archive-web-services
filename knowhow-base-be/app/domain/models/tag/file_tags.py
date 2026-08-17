from sqlalchemy import Column, String, Boolean, Float, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from uuid_extensions import uuid7

from app.infrastructure.db import Base


class FileTag(Base):
    __tablename__ = "file_tags"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid7)
    file_id = Column(UUID(as_uuid=True), ForeignKey("files.id"), nullable=False)
    tag_id = Column(UUID(as_uuid=True), ForeignKey("tags.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    def __repr__(self):
        return f"<FileTag(id={self.id}, file_id={self.file_id}, tag_id={self.tag_id})>"

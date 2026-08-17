from sqlalchemy import Column, String, Boolean, Float, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from uuid_extensions import uuid7

from app.infrastructure.db import Base


class Block(Base):
    __tablename__ = "blocks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid7)
    file_revision_id = Column(UUID(as_uuid=True), ForeignKey("file_revisions.id"), nullable=False)
    parent_block_id = Column(UUID(as_uuid=True), ForeignKey("blocks.id"), nullable=True)

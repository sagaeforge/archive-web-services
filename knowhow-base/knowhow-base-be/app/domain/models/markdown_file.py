from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.infrastructure.db import Base


# 태그와 파일의 다대다 관계를 위한 연결 테이블
file_tags = Table(
    "file_tags",
    Base.metadata,
    Column("file_id", Integer, ForeignKey("markdown_files.id"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True),
)

# 파일 간의 링크 관계를 위한 연결 테이블
file_links = Table(
    "file_links",
    Base.metadata,
    Column("source_id", Integer, ForeignKey("markdown_files.id"), primary_key=True),
    Column("target_id", Integer, ForeignKey("markdown_files.id"), primary_key=True),
)


class MarkdownFile(Base):
    __tablename__ = "markdown_files"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    # 논리적 경로 (그래프 시스템에서는 고유하지 않을 수 있음)
    path = Column(String, nullable=False, index=True)
    # 실제 저장된 파일명 (고유 ID 기반)
    storage_path = Column(String, nullable=False, unique=True, index=True)
    content = Column(Text, nullable=True)
    size = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 관계 정의
    tags = relationship("Tag", secondary=file_tags, back_populates="files")
    outgoing_links = relationship(
        "MarkdownFile",
        secondary=file_links,
        primaryjoin=id == file_links.c.source_id,
        secondaryjoin=id == file_links.c.target_id,
        backref="incoming_links",
    )

    def __repr__(self):
        return f"<MarkdownFile(id={self.id}, name='{self.name}', path='{self.path}', storage_path='{self.storage_path}')>"


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 관계 정의
    files = relationship("MarkdownFile", secondary=file_tags, back_populates="tags")

    def __repr__(self):
        return f"<Tag(id={self.id}, name='{self.name}')>"

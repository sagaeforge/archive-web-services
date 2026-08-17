from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class TagResponse(BaseModel):
    """태그 응답 스키마"""

    id: int
    name: str
    file_count: Optional[int] = None

    class Config:
        from_attributes = True


class MarkdownFileBase(BaseModel):
    """마크다운 파일 기본 스키마"""

    name: str
    path: str


class MarkdownFileCreate(MarkdownFileBase):
    """마크다운 파일 생성 스키마"""

    content: str = ""


class MultipleMarkdownFileCreate(BaseModel):
    """다중 마크다운 파일 생성 스키마"""

    files: List[MarkdownFileCreate]


class MarkdownFileUpdate(BaseModel):
    """마크다운 파일 업데이트 스키마"""

    content: str


class MarkdownFileResponse(MarkdownFileBase):
    """마크다운 파일 응답 스키마"""

    id: int
    content: str
    size: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    tags: List[str] = []
    incoming_links: List[str] = []
    outgoing_links: List[str] = []

    class Config:
        from_attributes = True


class MarkdownFileListItem(BaseModel):
    """마크다운 파일 목록 항목 스키마"""

    id: Optional[int] = None
    name: str
    path: str
    size: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    tags: List[str] = []

    class Config:
        from_attributes = True


class GraphNode(BaseModel):
    """그래프 노드 스키마"""

    id: str
    label: str
    path: str
    tags: List[str] = []


class GraphEdge(BaseModel):
    """그래프 엣지 스키마"""

    source: str
    target: str


class GraphResponse(BaseModel):
    """그래프 응답 스키마"""

    nodes: List[GraphNode]
    edges: List[GraphEdge]


class StorageConfig(BaseModel):
    """스토리지 설정 스키마"""

    storage_type: str = Field(
        "local", description="스토리지 타입 ('local', 'docker' 또는 's3')"
    )
    base_path: Optional[str] = Field(None, description="로컬 저장소 기본 경로")
    container_name: Optional[str] = Field(None, description="Docker 컨테이너 이름")
    container_path: Optional[str] = Field(None, description="Docker 컨테이너 내부 경로")
    local_temp_path: Optional[str] = Field(
        None, description="Docker 임시 파일 저장 경로 (로컬)"
    )
    endpoint_url: Optional[str] = Field(None, description="S3 엔드포인트 URL")
    bucket_name: Optional[str] = Field(None, description="S3 버킷 이름")
    region: Optional[str] = Field(None, description="S3 리전")
    access_key: Optional[str] = Field(None, description="S3 액세스 키")
    secret_key: Optional[str] = Field(None, description="S3 시크릿 키")

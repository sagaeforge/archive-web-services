from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from pathlib import Path as PathLib

from app.infrastructure.db import get_db
from app.infrastructure.storage.storage import FileStorage, FileStorageFactory
from app.domain.services.markdown_service import MarkdownService
from app.domain.services.storage_config_service import StorageConfigService
from app.domain.models.user import User
from app.api.dependencies.auth import get_current_active_user
from app.schemas.markdown import (
    MarkdownFileUpdate,
    MarkdownFileResponse,
    MarkdownFileListItem,
    GraphResponse,
    TagResponse,
    StorageConfig,
)


router = APIRouter()


# 의존성 주입
def get_storage_config_service() -> StorageConfigService:
    """스토리지 설정 서비스 제공"""
    return StorageConfigService()


def get_file_storage(
    current_user: User = Depends(get_current_active_user),
) -> FileStorage:
    """파일 스토리지 객체 제공"""
    return FileStorageFactory.create_storage(current_user=current_user)


def get_markdown_service(
    db: Session = Depends(get_db), file_storage: FileStorage = Depends(get_file_storage)
) -> MarkdownService:
    """마크다운 서비스 객체 제공"""
    return MarkdownService(db, file_storage)


@router.get("/markdown/files", response_model=List[MarkdownFileListItem])
def list_markdown_files(
    directory: str = Query("/", description="조회할 디렉토리 경로"),
    skip: int = Query(0, description="건너뛸 레코드 수"),
    limit: int = Query(100, description="최대 반환 레코드 수"),
    service: MarkdownService = Depends(get_markdown_service),
    current_user: User = Depends(get_current_active_user),
):
    """
    마크다운 파일 목록 조회
    """
    try:
        result = service.list_files(directory, skip, limit)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/markdown/files/{file_path:path}", response_model=MarkdownFileResponse)
def get_markdown_file(
    file_path: str = Path(..., description="마크다운 파일 경로"),
    service: MarkdownService = Depends(get_markdown_service),
    current_user: User = Depends(get_current_active_user),
):
    """
    마크다운 파일 조회
    """
    try:
        result = service.get_file(file_path)
        if not result:
            raise HTTPException(status_code=404, detail="File not found")
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/markdown/files/{file_path:path}", response_model=MarkdownFileResponse)
def update_markdown_file(
    file_data: MarkdownFileUpdate,
    file_path: str = Path(..., description="마크다운 파일 경로"),
    service: MarkdownService = Depends(get_markdown_service),
    current_user: User = Depends(get_current_active_user),
):
    """
    마크다운 파일 업데이트
    """
    try:
        result = service.update_file(file_path, file_data)
        if not result:
            raise HTTPException(status_code=404, detail="File not found")
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/markdown/files/{file_path:path}", response_model=None)
def delete_markdown_file(
    file_path: str = Path(..., description="마크다운 파일 경로"),
    service: MarkdownService = Depends(get_markdown_service),
    current_user: User = Depends(get_current_active_user),
):
    """
    마크다운 파일 삭제
    """
    deleted = service.delete_file(file_path)
    if not deleted:
        raise HTTPException(status_code=404, detail="File not found")
    return None


@router.get("/markdown/graph", response_model=GraphResponse)
def get_markdown_graph(
    directory: str = Query(
        "/", description="마크다운 파일 그래프를 생성할 디렉토리 경로"
    ),
    service: MarkdownService = Depends(get_markdown_service),
    current_user: User = Depends(get_current_active_user),
):
    """
    마크다운 파일 그래프 데이터 생성
    """
    return service.get_graph(directory)


@router.get("/markdown/tags", response_model=List[TagResponse])
def list_tags(
    service: MarkdownService = Depends(get_markdown_service),
    current_user: User = Depends(get_current_active_user),
):
    """
    모든 태그 목록 조회
    """
    return service.list_tags()


@router.get("/markdown/tags/{tag_name}", response_model=List[MarkdownFileListItem])
def get_files_by_tag(
    tag_name: str,
    service: MarkdownService = Depends(get_markdown_service),
    current_user: User = Depends(get_current_active_user),
):
    """
    특정 태그를 가진 파일 목록 조회
    """
    return service.search_by_tag(tag_name)


@router.get("/markdown/config", response_model=StorageConfig)
def get_storage_config(
    config_service: StorageConfigService = Depends(get_storage_config_service),
    current_user: User = Depends(get_current_active_user),
):
    """
    현재 스토리지 설정 조회
    """
    config = config_service.get_config()
    return StorageConfig(**config)


@router.put("/markdown/config", response_model=StorageConfig)
def update_storage_config(
    new_config: StorageConfig,
    config_service: StorageConfigService = Depends(get_storage_config_service),
    current_user: User = Depends(get_current_active_user),
):
    """
    스토리지 설정 업데이트 (재시작 필요)
    """
    updated_config = config_service.update_config(new_config)
    return StorageConfig(**updated_config)

from typing import List, Optional, Dict, Any, Union
from sqlalchemy.orm import Session
from pathlib import Path
import io

from app.domain.models.markdown_file import MarkdownFile, Tag
from app.infrastructure.storage.storage import FileStorage, FileMetadata
from app.schemas.markdown import MarkdownFileCreate, MarkdownFileUpdate


def get_markdown_file(db: Session, file_path: str) -> Optional[MarkdownFile]:
    """경로로 마크다운 파일 조회"""
    return db.query(MarkdownFile).filter(MarkdownFile.path == file_path).first()


def get_markdown_file_by_id(db: Session, file_id: int) -> Optional[MarkdownFile]:
    """ID로 마크다운 파일 조회"""
    return db.query(MarkdownFile).filter(MarkdownFile.id == file_id).first()


def get_markdown_files(
    db: Session,
    directory_path: str,
    skip: int = 0,
    limit: int = 100,
    filter_params: Optional[Dict[str, Any]] = None,
) -> List[MarkdownFile]:
    """마크다운 파일 목록 조회"""
    query = db.query(MarkdownFile)

    # 디렉토리 필터 적용
    if directory_path and directory_path != "/":
        query = query.filter(MarkdownFile.path.like(f"{directory_path}/%"))

    # 추가 필터 적용
    if filter_params:
        for field, value in filter_params.items():
            if hasattr(MarkdownFile, field) and value is not None:
                query = query.filter(getattr(MarkdownFile, field) == value)

    return query.offset(skip).limit(limit).all()


def create_markdown_file(
    db: Session, file_storage: FileStorage, file_data: MarkdownFileCreate
) -> MarkdownFile:
    """마크다운 파일 생성 - 그래프 방식"""
    # 파일 스토리지에 저장 (UUID 기반 저장)
    content_bytes = file_data.content.encode("utf-8")
    content_io = io.BytesIO(content_bytes)
    file_meta = file_storage.save(file_data.path, content_io)

    # storage_path는 파일 메타데이터에서 추출 (파일명 또는 상대 경로)
    # 이제 파일 메타데이터에는 uuid를 포함한 저장 경로가 포함됨
    storage_path = file_meta.path

    # 논리적 경로 설정 (사용자가 지정한 원래 경로)
    logical_path = file_data.path

    # DB에 파일 정보 저장
    db_file = MarkdownFile(
        name=Path(file_data.path).name,
        path=logical_path,
        storage_path=storage_path,
        content=file_data.content,
        size=file_meta.size,
    )

    # 파일 경로 중복 시 처리
    try:
        db.add(db_file)
        db.commit()
        db.refresh(db_file)
        return db_file
    except Exception as e:
        # 중복 키 등 오류 발생 시 롤백
        db.rollback()
        print(f"파일 생성 오류: {e}")

        # 이미 존재하는 파일인지 확인
        existing_file = get_markdown_file(db, logical_path)
        if existing_file:
            # 기존 파일 업데이트
            setattr(existing_file, "content", file_data.content)
            setattr(existing_file, "size", file_meta.size)
            setattr(existing_file, "storage_path", storage_path)
            db.commit()
            db.refresh(existing_file)
            return existing_file

        # 기타 오류 처리
        raise


def update_markdown_file(
    db: Session,
    file_storage: FileStorage,
    file_path: str,
    file_data: Union[MarkdownFileUpdate, Dict[str, Any]],
) -> Optional[MarkdownFile]:
    """마크다운 파일 업데이트"""
    db_file = get_markdown_file(db, file_path)
    if not db_file:
        return None

    # Pydantic 모델인 경우 내용 추출
    content = (
        file_data.content
        if isinstance(file_data, MarkdownFileUpdate)
        else file_data.get("content")
    )

    if content is not None:
        # 파일 스토리지에 저장
        content_bytes = content.encode("utf-8")
        content_io = io.BytesIO(content_bytes)
        file_meta = file_storage.save(file_path, content_io)

        # DB 정보 업데이트
        setattr(db_file, "content", content)
        setattr(db_file, "size", file_meta.size)

    db.commit()
    db.refresh(db_file)
    return db_file


def delete_markdown_file(
    db: Session, file_storage: FileStorage, file_path: str
) -> bool:
    """마크다운 파일 삭제"""
    db_file = get_markdown_file(db, file_path)
    if db_file:
        db.delete(db_file)
        db.commit()

    # 스토리지에서 파일 삭제
    return file_storage.delete(file_path)


def get_tag(db: Session, tag_name: str) -> Optional[Tag]:
    """태그 이름으로 조회"""
    return db.query(Tag).filter(Tag.name == tag_name).first()


def get_tags(db: Session) -> List[Tag]:
    """모든 태그 조회"""
    return db.query(Tag).all()


def get_files_by_tag(db: Session, tag_name: str) -> List[MarkdownFile]:
    """특정 태그를 가진 파일 조회"""
    tag = get_tag(db, tag_name)
    if not tag:
        return []
    return tag.files


def process_tags(db: Session, db_file: MarkdownFile, tag_names: List[str]) -> None:
    """마크다운 파일의 태그 처리"""
    for tag_name in tag_names:
        # 이미 있는 태그인지 확인
        tag = get_tag(db, tag_name)
        if not tag:
            # 새 태그 생성
            tag = Tag(name=tag_name)
            db.add(tag)

        # 파일에 태그 추가
        if tag not in db_file.tags:
            db_file.tags.append(tag)


def update_file_links(
    db: Session, db_file: MarkdownFile, linked_paths: List[str]
) -> None:
    """마크다운 파일의 링크 관계 업데이트"""
    # 기존 링크 정보 초기화
    db_file.outgoing_links = []

    # 각 링크에 대해 처리
    for linked_path in linked_paths:
        # 링크된 파일이 DB에 있는지 확인
        linked_file = get_markdown_file(db, linked_path)

        if linked_file:
            # DB에 있는 경우 링크 관계 추가
            db_file.outgoing_links.append(linked_file)

    db.commit()

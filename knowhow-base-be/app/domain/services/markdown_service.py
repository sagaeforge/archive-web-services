from typing import List, Dict, Any, Optional
from pathlib import Path
import io
from sqlalchemy.orm import Session

from app.domain.models.markdown_file import MarkdownFile, Tag
from app.infrastructure.storage.storage import FileStorage, FileMetadata
from app.domain.services.markdown_parser import MarkdownParser, MarkdownGraph
from app.schemas.markdown import (
    MarkdownFileCreate,
    MarkdownFileUpdate,
    MarkdownFileResponse,
)
from app.infrastructure.repositories import (
    get_markdown_file,
    get_markdown_file_by_id,
    get_markdown_files,
    create_markdown_file,
    update_markdown_file,
    delete_markdown_file,
    get_tag,
    get_tags,
    get_files_by_tag,
    process_tags,
    update_file_links,
)


class MarkdownService:
    """마크다운 파일 관리 서비스"""

    def __init__(self, db: Session, file_storage: FileStorage):
        """
        Args:
            db: 데이터베이스 세션
            file_storage: 파일 스토리지 인스턴스
        """
        self.db = db
        self.file_storage = file_storage
        self.parser = MarkdownParser(file_storage)
        self.graph = MarkdownGraph(file_storage, self.parser)

    def create_file(self, file_data: MarkdownFileCreate) -> Dict[str, Any]:
        """
        새 마크다운 파일 생성

        Args:
            file_data: 마크다운 파일 생성 데이터

        Returns:
            Dict[str, Any]: 생성된 마크다운 파일 정보
        """
        # 파일 생성
        db_file = create_markdown_file(self.db, self.file_storage, file_data)

        # 파일 메타데이터 파싱
        parsed_data = self.parser.parse_file(str(db_file.path))

        # 태그 처리
        process_tags(self.db, db_file, parsed_data.get("tags", []))

        # 링크 정보 업데이트
        self._update_links_with_parser(db_file, parsed_data.get("links", []))

        return self._format_file_response(db_file)

    def create_multiple_files(
        self, files_data: List[MarkdownFileCreate]
    ) -> List[Dict[str, Any]]:
        """
        여러 마크다운 파일 한 번에 생성

        Args:
            files_data: 마크다운 파일 생성 데이터 목록

        Returns:
            List[Dict[str, Any]]: 생성된 마크다운 파일 정보 목록
        """
        results = []

        for file_data in files_data:
            try:
                result = self.create_file(file_data)
                results.append(result)
            except Exception as e:
                # 오류가 발생해도 계속 진행
                results.append(
                    {"path": file_data.path, "name": file_data.name, "error": str(e)}
                )

        return results

    def update_file(
        self, file_path: str, file_data: MarkdownFileUpdate
    ) -> Optional[Dict[str, Any]]:
        """
        마크다운 파일 업데이트

        Args:
            file_path: 파일 경로
            file_data: 마크다운 파일 업데이트 데이터

        Returns:
            Optional[Dict[str, Any]]: 업데이트된 마크다운 파일 정보
        """
        # 파일 업데이트
        db_file = update_markdown_file(self.db, self.file_storage, file_path, file_data)
        if not db_file:
            return None

        # 파일 메타데이터 파싱
        parsed_data = self.parser.parse_file(file_path)

        # 태그 처리 - 기존 태그 삭제 후 새로 추가
        db_file.tags = []
        process_tags(self.db, db_file, parsed_data.get("tags", []))

        # 링크 정보 업데이트
        self._update_links_with_parser(db_file, parsed_data.get("links", []))

        return self._format_file_response(db_file)

    def get_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        마크다운 파일 조회

        Args:
            file_path: 파일 경로

        Returns:
            Optional[Dict[str, Any]]: 파일 정보
        """
        # DB에서 파일 정보 조회
        db_file = get_markdown_file(self.db, file_path)

        if not db_file:
            # 파일이 DB에 없지만 스토리지에 있는 경우
            if not self.file_storage.exists(file_path):
                return None

            # 파일 내용 파싱
            parsed_data = self.parser.parse_file(file_path)
            content = parsed_data.get("content", "")

            # DB에 정보 저장 및 반환
            file_data = MarkdownFileCreate(
                path=file_path, name=Path(file_path).name, content=content
            )
            return self.create_file(file_data)

        return self._format_file_response(db_file)

    def delete_file(self, file_path: str) -> bool:
        """
        마크다운 파일 삭제

        Args:
            file_path: 파일 경로

        Returns:
            bool: 삭제 성공 여부
        """
        return delete_markdown_file(self.db, self.file_storage, file_path)

    def list_files(
        self, directory_path: str, skip: int = 0, limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        디렉토리 내 마크다운 파일 목록 조회

        Args:
            directory_path: 디렉토리 경로
            skip: 건너뛸 레코드 수
            limit: 최대 반환 레코드 수

        Returns:
            List[Dict[str, Any]]: 파일 정보 목록
        """
        # DB에서 파일 목록 조회
        db_files = get_markdown_files(self.db, directory_path, skip, limit)

        # 스토리지에서 추가 파일 검색
        storage_files = self.file_storage.list_files(directory_path)

        # DB에 없는 파일 추가
        db_file_paths = [str(db_file.path) for db_file in db_files]
        result = [self._format_file_list_item(db_file) for db_file in db_files]

        for file_meta in storage_files:
            if file_meta.path.endswith(".md") and file_meta.path not in db_file_paths:
                result.append(
                    {
                        "id": None,
                        "name": file_meta.name,
                        "path": file_meta.path,
                        "size": file_meta.size,
                        "created_at": file_meta.created_at,
                        "updated_at": file_meta.updated_at,
                        "tags": [],
                    }
                )

        return result

    def get_graph(self, directory_path: str) -> Dict[str, Any]:
        """
        마크다운 파일 그래프 데이터 생성

        Args:
            directory_path: 디렉토리 경로

        Returns:
            Dict[str, Any]: 그래프 데이터
        """
        return self.graph.build_graph(directory_path)

    def search_by_tag(self, tag_name: str) -> List[Dict[str, Any]]:
        """
        특정 태그를 가진 파일 검색

        Args:
            tag_name: 태그 이름

        Returns:
            List[Dict[str, Any]]: 검색된 파일 정보 목록
        """
        files = get_files_by_tag(self.db, tag_name)
        return [self._format_file_list_item(file) for file in files]

    def list_tags(self) -> List[Dict[str, Any]]:
        """
        모든 태그 목록 조회

        Returns:
            List[Dict[str, Any]]: 태그 정보 목록
        """
        tags = get_tags(self.db)
        return [
            {"id": tag.id, "name": tag.name, "file_count": len(tag.files)}
            for tag in tags
        ]

    def _update_links_with_parser(
        self, db_file: MarkdownFile, links: List[str]
    ) -> None:
        """
        마크다운 파서를 이용한 링크 정보 업데이트

        Args:
            db_file: 마크다운 파일 DB 객체
            links: 마크다운 파서가 추출한 링크 목록
        """
        resolved_links = []

        for link in links:
            # 상대 경로 해결
            current_dir = Path(str(db_file.path)).parent
            link_path = self._resolve_link_path(current_dir, link)
            resolved_links.append(link_path)

            # 링크된 파일이 저장소에는 있지만 DB에 없는 경우 DB에 추가
            if self.file_storage.exists(link_path) and not get_markdown_file(
                self.db, link_path
            ):
                # 파일 내용 파싱
                parsed_data = self.parser.parse_file(link_path)
                content = parsed_data.get("content", "")

                # DB에 정보 저장
                file_data = MarkdownFileCreate(
                    path=link_path, name=Path(link_path).name, content=content
                )
                create_markdown_file(self.db, self.file_storage, file_data)

        # 링크 관계 업데이트
        update_file_links(self.db, db_file, resolved_links)

    def _resolve_link_path(self, current_dir: Path, link: str) -> str:
        """
        상대 경로 링크를 절대 경로로 변환

        Args:
            current_dir: 현재 파일이 위치한 디렉토리
            link: 링크 경로

        Returns:
            str: 해결된 파일 경로
        """
        link_path = current_dir / link

        # .md 확장자 없는 경우 추가
        if not link_path.suffix:
            link_path = link_path.with_suffix(".md")

        return str(link_path)

    def _format_file_response(self, db_file: MarkdownFile) -> Dict[str, Any]:
        """
        MarkdownFile 객체를 응답 형식으로 변환

        Args:
            db_file: 마크다운 파일 DB 객체

        Returns:
            Dict[str, Any]: 응답 형식으로 변환된 파일 정보
        """
        return {
            "id": db_file.id,
            "name": db_file.name,
            "path": db_file.path,
            "content": db_file.content,
            "size": db_file.size,
            "created_at": db_file.created_at,
            "updated_at": db_file.updated_at,
            "tags": [tag.name for tag in db_file.tags],
            "incoming_links": [link.path for link in db_file.incoming_links],
            "outgoing_links": [link.path for link in db_file.outgoing_links],
        }

    def _format_file_list_item(self, db_file: MarkdownFile) -> Dict[str, Any]:
        """
        MarkdownFile 객체를 목록 항목 형식으로 변환

        Args:
            db_file: 마크다운 파일 DB 객체

        Returns:
            Dict[str, Any]: 목록 항목 형식으로 변환된 파일 정보
        """
        return {
            "id": db_file.id,
            "name": db_file.name,
            "path": db_file.path,
            "size": db_file.size,
            "created_at": db_file.created_at,
            "updated_at": db_file.updated_at,
            "tags": [tag.name for tag in db_file.tags],
        }

import re
import yaml
from typing import List, Dict, Any, Optional
from pathlib import Path

from app.infrastructure.storage.storage import FileStorage, FileMetadata


class MarkdownParser:
    """마크다운 파일 분석 및 링크 추출 서비스"""

    def __init__(self, file_storage: FileStorage):
        """
        Args:
            file_storage: 파일 스토리지 인스턴스
        """
        self.file_storage = file_storage

    def extract_links(self, content: str) -> List[str]:
        """
        마크다운 텍스트에서 링크 추출

        Args:
            content: 마크다운 텍스트 내용

        Returns:
            List[str]: 추출된 링크 목록
        """
        # 마크다운 링크 추출 - [텍스트](링크) 형식
        md_links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", content)
        # 위키 링크 추출 - [[링크]] 형식
        wiki_links = re.findall(r"\[\[([^\]]+)\]\]", content)

        result = []
        # 일반 마크다운 링크에서 URL 추출
        for _, url in md_links:
            # 외부 링크는 제외하고 내부 파일 링크만 수집
            if not url.startswith(("http://", "https://", "ftp://")):
                result.append(url)

        # 위키 링크
        for link in wiki_links:
            result.append(link)

        return result

    def extract_frontmatter(self, content: str) -> Dict[str, Any]:
        """
        마크다운 텍스트에서 YAML 프론트매터 추출

        Args:
            content: 마크다운 텍스트 내용

        Returns:
            Dict[str, Any]: 추출된 메타데이터
        """
        frontmatter_match = re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL)
        if frontmatter_match:
            try:
                yaml_content = frontmatter_match.group(1)
                metadata = yaml.safe_load(yaml_content) or {}
                return metadata
            except Exception:
                pass

        return {}

    def get_tags(self, metadata: Dict[str, Any]) -> List[str]:
        """
        메타데이터에서 태그 추출

        Args:
            metadata: 파일 메타데이터

        Returns:
            List[str]: 추출된 태그 목록
        """
        tags = metadata.get("tags", [])
        if isinstance(tags, str):
            # 쉼표로 구분된 태그 문자열 처리
            return [tag.strip() for tag in tags.split(",")]
        elif isinstance(tags, list):
            return tags
        return []

    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """
        파일 내용을 파싱하여 메타데이터와 링크 정보 추출

        Args:
            file_path: 파일 경로

        Returns:
            Dict[str, Any]: 파싱된 파일 정보
        """
        try:
            content = self.file_storage.read(file_path).decode("utf-8")
        except FileNotFoundError:
            return {"content": "", "links": [], "metadata": {}, "tags": []}

        links = self.extract_links(content)
        metadata = self.extract_frontmatter(content)
        tags = self.get_tags(metadata)

        return {"content": content, "links": links, "metadata": metadata, "tags": tags}


class MarkdownGraph:
    """마크다운 파일들의 링크 관계를 분석하여 그래프 데이터 생성"""

    def __init__(self, file_storage: FileStorage, parser: MarkdownParser):
        """
        Args:
            file_storage: 파일 스토리지 인스턴스
            parser: 마크다운 파서 인스턴스
        """
        self.file_storage = file_storage
        self.parser = parser

    def build_graph(self, directory_path: str) -> Dict[str, Any]:
        """
        마크다운 파일들의 링크를 분석하여 그래프 데이터 생성

        Args:
            directory_path: 분석할 디렉토리 경로

        Returns:
            Dict[str, Any]: 그래프 데이터 (노드와 엣지 정보)
        """
        nodes = []
        edges = []

        # 모든 마크다운 파일 수집
        all_files = []
        self._collect_md_files(directory_path, all_files)

        # 노드 생성
        node_map = {}  # 파일 경로 -> 노드 ID 매핑
        for idx, file_path in enumerate(all_files):
            file_name = Path(file_path).name
            node_id = f"node_{idx}"
            node_map[file_path] = node_id

            parsed_data = self.parser.parse_file(file_path)
            tags = parsed_data.get("tags", [])

            nodes.append(
                {"id": node_id, "label": file_name, "path": file_path, "tags": tags}
            )

        # 엣지 생성
        for file_path in all_files:
            source_id = node_map[file_path]
            parsed_data = self.parser.parse_file(file_path)

            for link in parsed_data["links"]:
                # 상대 경로 해결
                current_dir = Path(file_path).parent
                link_path = self._resolve_link_path(current_dir, link)

                # 존재하는 파일인 경우에만 엣지 추가
                if link_path in node_map:
                    target_id = node_map[link_path]
                    edges.append({"source": source_id, "target": target_id})

        return {"nodes": nodes, "edges": edges}

    def _collect_md_files(self, directory_path: str, result: List[str]) -> None:
        """
        특정 디렉토리의 모든 마크다운 파일을 재귀적으로 수집

        Args:
            directory_path: 디렉토리 경로
            result: 결과를 저장할 리스트 (수정됨)
        """
        files = self.file_storage.list_files(directory_path)

        for file_meta in files:
            if isinstance(file_meta, FileMetadata):
                file_path = file_meta.path
                if file_path.endswith(".md"):
                    result.append(file_path)
                elif self.file_storage.exists(file_path) and Path(file_path).is_dir():
                    self._collect_md_files(file_path, result)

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

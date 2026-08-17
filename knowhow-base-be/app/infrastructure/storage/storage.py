from abc import ABC, abstractmethod
from typing import List, Optional, BinaryIO, Dict, Any
from pathlib import Path
import shutil
import uuid
import os
from datetime import datetime


class FileMetadata:
    """파일의 메타데이터를 표현하는 클래스"""

    def __init__(
        self,
        id: str,
        name: str,
        path: str,
        content_type: str,
        size: int,
        created_at: datetime,
        updated_at: datetime,
        tags: Optional[List[str]] = None,
        links: Optional[List[str]] = None,
    ):
        self.id = id
        self.name = name
        self.path = path
        self.content_type = content_type
        self.size = size
        self.created_at = created_at
        self.updated_at = updated_at
        self.tags = tags or []
        self.links = links or []


class FileStorage(ABC):
    """파일 저장소 추상 인터페이스"""

    @abstractmethod
    def save(self, file_path: str, content: BinaryIO) -> FileMetadata:
        """파일을 저장하고 메타데이터 반환"""
        pass

    @abstractmethod
    def read(self, file_path: str) -> bytes:
        """파일 내용을 읽기"""
        pass

    @abstractmethod
    def delete(self, file_path: str) -> bool:
        """파일 삭제"""
        pass

    @abstractmethod
    def list_files(self, directory_path: str) -> List[FileMetadata]:
        """디렉토리 내 파일 목록 가져오기"""
        pass

    @abstractmethod
    def exists(self, file_path: str) -> bool:
        """파일 존재 여부 확인"""
        pass

    @abstractmethod
    def copy(self, source_path: str, destination_path: str) -> FileMetadata:
        """파일 복사"""
        pass

    @abstractmethod
    def move(self, source_path: str, destination_path: str) -> FileMetadata:
        """파일 이동/이름 변경"""
        pass

    @abstractmethod
    def create_directory(self, directory_path: str) -> bool:
        """디렉토리 생성"""
        pass


class LocalFileStorage(FileStorage):
    """로컬 파일 시스템 스토리지 구현체"""

    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _get_absolute_path(self, file_path: str) -> Path:
        # 파일 경로에서 특수 문자 및 공백 처리
        normalized_path = file_path.replace("\\", "/")
        return self.base_path / normalized_path

    def _create_metadata(self, file_path: str) -> FileMetadata:
        abs_path = self._get_absolute_path(file_path)
        stat = abs_path.stat()

        return FileMetadata(
            id=str(uuid.uuid4()),
            name=abs_path.name,
            path=file_path,
            content_type=(
                "text/markdown"
                if file_path.endswith(".md")
                else "application/octet-stream"
            ),
            size=stat.st_size,
            created_at=datetime.fromtimestamp(stat.st_ctime),
            updated_at=datetime.fromtimestamp(stat.st_mtime),
            tags=[],
            links=[],
        )

    def save(self, file_path: str, content: BinaryIO) -> FileMetadata:
        """
        파일을 저장하고 메타데이터 반환
        그래프 방식: file_path는 논리적 경로로 사용하고, 실제 저장은 UUID로 수행
        """
        # 파일 경로 정규화
        logical_path = file_path.replace("\\", "/")

        # 파일명 추출
        filename = (
            logical_path.rsplit("/", 1)[-1] if "/" in logical_path else logical_path
        )

        # 안전한 파일명으로 변환
        for char in '<>:"/\\|?*':
            filename = filename.replace(char, "_")

        # 고유 ID 생성 및 파일명에 추가
        unique_id = uuid.uuid4().hex
        storage_filename = f"{unique_id}_{filename}"

        # 파일을 루트에 저장 (폴더 구조 없음)
        physical_path = self.base_path / storage_filename

        try:
            # 파일 저장
            with open(str(physical_path), "wb") as f:
                f.write(content.read())

            # 메타데이터 생성
            stat = physical_path.stat()

            return FileMetadata(
                id=unique_id,
                name=filename,
                path=logical_path,  # 논리적 경로는 그대로 유지
                content_type=(
                    "text/markdown"
                    if filename.endswith(".md")
                    else "application/octet-stream"
                ),
                size=stat.st_size,
                created_at=datetime.fromtimestamp(stat.st_ctime),
                updated_at=datetime.fromtimestamp(stat.st_mtime),
                tags=[],
                links=[],
            )
        except Exception as e:
            print(f"파일 저장 오류: {e}")
            # 오류 처리를 위해 다시 시도
            try:
                # 더 안전한 이름으로 다시 시도
                storage_filename = f"{unique_id}_file.md"
                physical_path = self.base_path / storage_filename

                with open(str(physical_path), "wb") as f:
                    content.seek(0)
                    f.write(content.read())

                # 메타데이터 생성
                stat = physical_path.stat()

                return FileMetadata(
                    id=unique_id,
                    name=filename,
                    path=logical_path,
                    content_type=(
                        "text/markdown"
                        if filename.endswith(".md")
                        else "application/octet-stream"
                    ),
                    size=stat.st_size,
                    created_at=datetime.fromtimestamp(stat.st_ctime),
                    updated_at=datetime.fromtimestamp(stat.st_mtime),
                    tags=[],
                    links=[],
                )
            except Exception as final_e:
                print(f"최종 파일 저장 오류: {final_e}")
                raise

    def read(self, file_path: str) -> bytes:
        """
        파일 내용 읽기 - file_path가 고유 ID로 시작하는 경우 직접 찾고,
        그렇지 않은 경우 경로 기반으로 데이터베이스에서 검색해야 함
        """
        # 파일 경로가 ID 형식인지 확인 (UUID_filename)
        if "_" in file_path and len(file_path.split("_")[0]) == 32:
            # 직접 파일명으로 접근
            abs_path = self.base_path / file_path
        else:
            # 모든 파일 탐색하여 논리적 경로가 일치하는 파일 찾기
            for item in self.base_path.glob("*"):
                if item.is_file() and len(item.name.split("_")[0]) == 32:
                    # 이 파일의 메타데이터를 확인해야 하지만 여기서는 직접 구현 불가
                    # 데이터베이스에서 검색해야 함
                    pass

            # 찾지 못했다면 원래 방식으로 시도
            abs_path = self._get_absolute_path(file_path)

        if not abs_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        with open(str(abs_path), "rb") as f:
            return f.read()

    def delete(self, file_path: str) -> bool:
        abs_path = self._get_absolute_path(file_path)

        if not abs_path.exists():
            return False

        if abs_path.is_dir():
            shutil.rmtree(abs_path)
        else:
            abs_path.unlink()

        return True

    def list_files(self, directory_path: str) -> List[FileMetadata]:
        """
        파일 목록 가져오기 - 그래프 방식에서는 모든 파일을 한꺼번에 반환하고
        디렉토리 필터링은 논리적 경로 기반으로 클라이언트/서비스 계층에서 처리
        """
        result = []
        # 루트 디렉토리의 모든 파일 조회
        for item in self.base_path.glob("*"):
            if item.is_file():
                try:
                    # UUID 형식인지 확인
                    parts = item.name.split("_", 1)
                    if len(parts) > 1 and len(parts[0]) == 32:
                        file_id = parts[0]
                        file_name = parts[1]

                        # 여기서는 논리적 경로를 알 수 없으므로 물리적 경로 반환
                        # 실제로는 데이터베이스에서 논리적 경로를 가져와야 함
                        result.append(
                            FileMetadata(
                                id=file_id,
                                name=file_name,
                                path=str(item.relative_to(self.base_path)).replace(
                                    "\\", "/"
                                ),
                                content_type=(
                                    "text/markdown"
                                    if item.name.endswith(".md")
                                    else "application/octet-stream"
                                ),
                                size=item.stat().st_size,
                                created_at=datetime.fromtimestamp(item.stat().st_ctime),
                                updated_at=datetime.fromtimestamp(item.stat().st_mtime),
                                tags=[],
                                links=[],
                            )
                        )
                except (ValueError, IndexError):
                    # 기본 경로 외부의 파일이나 특수 경로는 무시
                    continue

        return result

    def exists(self, file_path: str) -> bool:
        return self._get_absolute_path(file_path).exists()

    def copy(self, source_path: str, destination_path: str) -> FileMetadata:
        src_abs_path = self._get_absolute_path(source_path)
        dst_abs_path = self._get_absolute_path(destination_path)

        if not src_abs_path.exists():
            raise FileNotFoundError(f"Source file not found: {source_path}")

        dst_abs_path.parent.mkdir(parents=True, exist_ok=True)

        if src_abs_path.is_dir():
            shutil.copytree(src_abs_path, dst_abs_path)
        else:
            shutil.copy2(str(src_abs_path), str(dst_abs_path))

        return self._create_metadata(destination_path)

    def move(self, source_path: str, destination_path: str) -> FileMetadata:
        src_abs_path = self._get_absolute_path(source_path)
        dst_abs_path = self._get_absolute_path(destination_path)

        if not src_abs_path.exists():
            raise FileNotFoundError(f"Source file not found: {source_path}")

        dst_abs_path.parent.mkdir(parents=True, exist_ok=True)

        # 윈도우 환경에서 안전하게 이동
        try:
            shutil.move(str(src_abs_path), str(dst_abs_path))
        except (PermissionError, OSError):
            # 파일명 문제가 있을 경우 복사 후 삭제 방식으로 처리
            if src_abs_path.is_dir():
                shutil.copytree(str(src_abs_path), str(dst_abs_path))
                shutil.rmtree(str(src_abs_path))
            else:
                shutil.copy2(str(src_abs_path), str(dst_abs_path))
                src_abs_path.unlink()

        return self._create_metadata(destination_path)

    def create_directory(self, directory_path: str) -> bool:
        abs_path = self._get_absolute_path(directory_path)
        abs_path.mkdir(parents=True, exist_ok=True)
        return True


class FileStorageFactory:
    """파일 스토리지 객체를 생성하는 팩토리 클래스"""

    @staticmethod
    def create_storage(
        storage_type: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None,
        current_user: Optional[Any] = None,
    ) -> FileStorage:
        """
        스토리지 타입과 설정에 따라 적절한 파일 스토리지 객체 생성

        Args:
            storage_type: 스토리지 타입 ("local"), None이면 설정 서비스에서 가져옴
            config: 스토리지 구성 정보, None이면 설정 서비스에서 가져옴
            current_user: 현재 로그인한 사용자 객체, None이면 기본 저장소 사용

        Returns:
            FileStorage: 생성된 파일 스토리지 객체

        Raises:
            ValueError: 지원하지 않는 스토리지 타입일 경우
        """
        # 설정 서비스가 있으면 사용
        try:
            from app.domain.services.storage_config_service import StorageConfigService

            if config is None:
                config_service = StorageConfigService()
                config_dict = config_service.get_raw_config()
                if config is None:
                    config = config_dict

            # 스토리지 타입 가져오기 (항상 local 사용)
            storage_type = "local"
        except ImportError:
            # 서비스를 사용할 수 없는 경우 기본값 사용
            if config is None:
                config = {"base_path": "./data"}
            storage_type = "local"

        # 사용자별 저장소 경로 설정
        base_path = config.get("base_path", "./data")

        # 경로 정규화 - 백슬래시를 슬래시로 변환
        base_path = base_path.replace("\\", "/")

        if current_user is not None and hasattr(current_user, "email"):
            # 사용자별 저장소 경로 설정 (User 모델의 메서드 활용)
            if hasattr(current_user, "get_storage_dirname"):
                email_dirname = current_user.get_storage_dirname()
            else:
                # 메서드가 없는 경우 직접 계산
                email_dirname = current_user.email.replace("@", "_at_").replace(
                    ".", "_dot_"
                )

            # 사용자별 저장소 경로 설정
            user_path = f"{base_path}/{email_dirname}"

            # 경로 정규화 및 설정
            user_path = user_path.replace("\\", "/")
            config["base_path"] = user_path

            # 사용자 디렉토리 미리 생성
            try:
                os.makedirs(user_path, exist_ok=True)
            except Exception as e:
                print(f"사용자 디렉토리 생성 오류: {e}")

        # LocalFileStorage만 사용
        return LocalFileStorage(config.get("base_path", "./data"))

    @staticmethod
    def delete_user_storage(current_user: Any) -> bool:
        """
        사용자의 스토리지 디렉토리를 삭제합니다.

        Args:
            current_user: 삭제할 사용자의 객체

        Returns:
            bool: 삭제 성공 여부
        """
        if current_user is None or not hasattr(current_user, "email"):
            return False

        try:
            # 설정 가져오기
            try:
                from app.domain.services.storage_config_service import (
                    StorageConfigService,
                )

                config_service = StorageConfigService()
                config = config_service.get_raw_config()
                base_path = config.get("base_path", "./data/markdown")
            except ImportError:
                base_path = "./data/markdown"

            # 경로 정규화
            base_path = base_path.replace("\\", "/")

            # 사용자별 저장소 경로 계산
            if hasattr(current_user, "get_storage_dirname"):
                email_dirname = current_user.get_storage_dirname()
            else:
                email_dirname = current_user.email.replace("@", "_at_").replace(
                    ".", "_dot_"
                )

            # 사용자 디렉토리 경로
            user_path = f"{base_path}/{email_dirname}"
            user_path = user_path.replace("\\", "/")

            # 디렉토리 존재 여부 확인 및 삭제
            if os.path.exists(user_path):
                # 삭제 시도
                try:
                    shutil.rmtree(user_path)
                    print(
                        f"사용자 {current_user.email}의 샌드박스 삭제 완료: {user_path}"
                    )
                    return True
                except Exception as e:
                    print(f"사용자 샌드박스 삭제 실패 (권한 또는 I/O 오류): {e}")
                    return False
            else:
                print(f"사용자 샌드박스가 존재하지 않음: {user_path}")
                return True  # 이미 없는 경우도 성공으로 처리
        except Exception as e:
            print(f"사용자 스토리지 삭제 중 예상치 못한 오류: {e}")

        return False

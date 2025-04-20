import os
from typing import Dict, Any
from app.schemas.markdown import StorageConfig


class StorageConfigService:
    """스토리지 설정 관리 서비스"""

    # 싱글톤 패턴을 위한 클래스 변수
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(StorageConfigService, cls).__new__(cls)
            cls._instance._init_config()
        return cls._instance

    def _init_config(self):
        """설정 초기화"""
        self.config = {
            "storage_type": "local",  # 항상 로컬 파일 시스템 사용
            "base_path": os.getenv("STORAGE_BASE_PATH", "./data/markdown"),
            # Docker 스토리지 설정 (사용하지 않음)
            "container_name": os.getenv("DOCKER_CONTAINER_NAME", "markdown_storage"),
            "container_path": os.getenv("DOCKER_CONTAINER_PATH", "/data"),
            "local_temp_path": os.getenv(
                "DOCKER_LOCAL_TEMP_PATH", "/tmp/docker_storage"
            ),
            # S3 스토리지 설정 (사용하지 않음)
            "bucket_name": os.getenv("S3_BUCKET_NAME"),
            "region": os.getenv("S3_REGION"),
            "access_key": os.getenv("AWS_ACCESS_KEY"),
            "secret_key": os.getenv("AWS_SECRET_KEY"),
        }

    def get_config(self) -> Dict[str, Any]:
        """
        현재 스토리지 설정 조회

        Returns:
            Dict[str, Any]: 마스킹된 설정 정보
        """
        # 설정 복사본 생성
        config = dict(self.config)

        # 시크릿 키는 마스킹 처리
        if "secret_key" in config and config["secret_key"]:
            config["secret_key"] = "********"

        return config

    def get_raw_config(self) -> Dict[str, Any]:
        """
        원본 스토리지 설정 조회 (내부 사용)

        Returns:
            Dict[str, Any]: 원본 설정 정보
        """
        return self.config

    def update_config(self, new_config: StorageConfig) -> Dict[str, Any]:
        """
        스토리지 설정 업데이트

        Args:
            new_config: 새 설정 정보

        Returns:
            Dict[str, Any]: 업데이트된 마스킹된 설정 정보
        """
        # 스토리지 타입은 항상 "local"로 유지
        self.config["storage_type"] = "local"

        # 로컬 스토리지 설정
        if new_config.base_path:
            self.config["base_path"] = new_config.base_path

        # Docker 스토리지 설정 (사용하지 않음)
        # S3 스토리지 설정 (사용하지 않음)

        return self.get_config()

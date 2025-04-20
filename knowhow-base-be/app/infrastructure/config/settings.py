import os
from typing import Any, Dict, List, Optional

from pydantic import PostgresDsn, field_validator, ValidationInfo
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Knowhow Base API"
    DEBUG: bool = True
    SECRET_KEY: str = "your_secret_key_here"
    PORT: int = 8080

    # JWT 설정
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    # Google OAuth 설정
    GOOGLE_CLIENT_ID: str = os.environ.get("GOOGLE_CLIENT_ID", "")
    GOOGLE_CLIENT_SECRET: str = os.environ.get("GOOGLE_CLIENT_SECRET", "")
    GOOGLE_REDIRECT_URI: str = os.environ.get(
        "GOOGLE_REDIRECT_URI", "http://localhost:8080/api/v1/auth/google/callback"
    )

    # CORS 설정
    CORS_ORIGINS: List[str] = [
        "*"
    ]  # 개발 환경에서는 "*" 허용, 운영 환경에서는 구체적인 도메인 지정

    # 정적 파일 경로
    STATIC_RESOURCES_DIR: str = "app/api/resources"
    STATIC_FILES_DIR: str = "app/api/resources/static"

    # Docker 스토리지 설정
    STORAGE_TYPE: str = "local"
    DOCKER_CONTAINER_NAME: str = "markdown_storage"
    DOCKER_CONTAINER_PATH: str = "/data"
    DOCKER_LOCAL_TEMP_PATH: str = "/tmp/docker_storage"

    # PostgreSQL DB 설정
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_DB: str = "fastapi_db"
    POSTGRES_PORT: str = "5432"
    DATABASE_URL: Optional[str] = None

    # 데이터베이스 연결 풀 설정
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 1800

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def assemble_db_connection(cls, v: Optional[str], info: ValidationInfo) -> Any:
        if isinstance(v, str):
            return v

        values = info.data
        return PostgresDsn.build(
            scheme="postgresql",
            username=values.get("POSTGRES_USER"),
            password=values.get("POSTGRES_PASSWORD"),
            host=values.get("POSTGRES_SERVER"),
            port=values.get("POSTGRES_PORT"),
            path=f"/{values.get('POSTGRES_DB') or ''}",
        )

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

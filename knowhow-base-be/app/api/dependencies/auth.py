from fastapi import Depends, HTTPException, status, Header
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from typing import Optional

from app.domain.services.auth_service import AuthService
from app.domain.models.user import User
from app.infrastructure.db import get_db

# API 키 헤더를 사용한 인증 (OAuth2 대신)
API_KEY_NAME = "Authorization"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    """인증 서비스 객체 제공"""
    return AuthService(db)


async def get_current_user(
    api_key: Optional[str] = Depends(api_key_header),
    service: AuthService = Depends(get_auth_service),
) -> User:
    """현재 인증된 사용자를 가져옵니다."""
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="인증 정보가 없습니다",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Bearer 토큰 형식 처리
    if api_key.startswith("Bearer "):
        token = api_key.replace("Bearer ", "")
    else:
        token = api_key

    # 토큰으로 사용자 확인
    user = service.get_current_user(token)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="인증 정보가 유효하지 않습니다",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """현재 활성화된 사용자를 가져옵니다."""
    # Column[bool]을 Python bool로 변환
    is_active = (
        bool(current_user.is_active) if current_user.is_active is not None else False
    )

    if not is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="비활성화된 계정입니다",
        )
    return current_user

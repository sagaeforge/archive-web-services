from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.infrastructure.db import get_db
from app.domain.services.user_service import UserService
from app.domain.models.user import User
from app.api.dependencies.auth import get_current_active_user
from app.schemas.user import UserResponse

router = APIRouter()


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """사용자 서비스 객체 제공"""
    return UserService(db)


@router.get("/users/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """현재 로그인한 사용자 정보 조회"""
    return current_user


@router.delete("/users/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_current_user(
    current_user: User = Depends(get_current_active_user),
    service: UserService = Depends(get_user_service),
):
    """현재 로그인한 사용자 탈퇴 처리 (완전 삭제)"""
    # 객체에서 이메일 값을 문자열로 추출
    email = str(current_user.email)

    success = service.delete_user(email)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="사용자 탈퇴 처리 중 오류가 발생했습니다.",
        )
    return None


@router.get("/users")
async def list_users(
    skip: int = 0,
    limit: int = 100,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_active_user),
):
    """사용자 목록 조회"""
    users = service.list_all_users(skip, limit)
    return [{"id": user.id, "email": user.email, "name": user.name} for user in users]

from typing import Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime


class UserBase(BaseModel):
    """사용자 기본 스키마"""

    email: EmailStr
    name: Optional[str] = None
    picture: Optional[str] = None
    is_active: bool = True


class UserCreate(UserBase):
    """사용자 생성 스키마"""

    pass


class UserUpdate(BaseModel):
    """사용자 업데이트 스키마"""

    email: Optional[EmailStr] = None
    name: Optional[str] = None
    picture: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """사용자 응답 스키마"""

    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    """인증 토큰 스키마"""

    access_token: str
    token_type: str = "bearer"
    user: UserResponse
    usage_guide: Optional[str] = (
        "상단의 'Authorize' 버튼을 클릭하고 'Bearer ' + access_token 값을 입력하세요"
    )


class TokenData(BaseModel):
    """토큰 데이터 스키마"""

    sub: str  # 사용자 식별자(이메일)
    exp: Optional[datetime] = None


class TestLoginRequest(BaseModel):
    """테스트용 로그인 요청 스키마"""

    email: EmailStr
    test_key: str = "test-login-key"

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import Optional

from app.infrastructure.db import get_db
from app.domain.services.auth_service import AuthService
from app.infrastructure.config.settings import settings
from app.schemas.user import Token, TestLoginRequest

router = APIRouter()


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    """인증 서비스 객체 제공"""
    return AuthService(db)


@router.get("/auth/google/login")
async def login_with_google(request: Request):
    """구글 로그인 페이지로 리다이렉트"""
    google_auth_url = f"https://accounts.google.com/o/oauth2/auth"
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "email profile",
        "access_type": "offline",
        "prompt": "select_account",
    }

    # URL 파라미터 구성
    query_string = "&".join([f"{key}={value}" for key, value in params.items()])
    auth_url = f"{google_auth_url}?{query_string}"

    # Swagger UI에서는 리다이렉션을 제대로 처리하지 못하므로 URL만 반환하는 옵션 추가
    user_agent = request.headers.get("user-agent", "").lower()

    # Swagger UI에서의 요청인 경우 URL 정보만 반환
    if "swagger" in user_agent or "openapi" in user_agent:
        return {"login_url": auth_url, "message": "이 URL로 직접 이동하여 로그인하세요"}

    # 일반 브라우저 요청은 리다이렉트 처리
    return RedirectResponse(url=auth_url)


@router.get("/auth/google/callback", response_model=Token)
async def google_auth_callback(
    code: str, service: AuthService = Depends(get_auth_service)
):
    """구글 인증 콜백 처리"""
    # 인증 코드를 토큰으로 교환
    token_data = service.exchange_code_for_token(code)
    if not token_data:
        raise HTTPException(status_code=400, detail="인증 코드 교환 실패")

    # 액세스 토큰 가져오기
    access_token = token_data.get("access_token")
    if not access_token:
        raise HTTPException(status_code=400, detail="액세스 토큰 누락")

    # 액세스 토큰으로 사용자 정보 조회
    user_info = service.get_google_user_info(access_token)
    if not user_info:
        raise HTTPException(status_code=400, detail="사용자 정보 조회 실패")

    # 사용자 정보 검증
    if not user_info.get("email") or not user_info.get("verified_email", False):
        raise HTTPException(status_code=400, detail="이메일 인증이 필요합니다")

    # 사용자 생성 또는 조회
    user = service.get_or_create_user(user_info)

    # 액세스 토큰 생성
    token_result = service.create_access_token(user)
    return token_result


@router.post("/auth/google/token", response_model=Token)
async def google_login_with_token(
    token: str, service: AuthService = Depends(get_auth_service)
):
    """구글 ID 토큰을 통한 로그인(모바일/프론트엔드용)"""
    # 구글 토큰 검증
    user_data = service.verify_google_token(token)
    if not user_data:
        raise HTTPException(status_code=400, detail="잘못된 토큰입니다")

    # 이메일 인증 확인
    if not user_data.get("email") or not user_data.get("email_verified", False):
        raise HTTPException(status_code=400, detail="이메일 인증이 필요합니다")

    # 사용자 생성 또는 조회
    user = service.get_or_create_user(user_data)

    # 액세스 토큰 생성
    token_result = service.create_access_token(user)
    return token_result


# 테스트용 로그인 엔드포인트 추가
@router.post("/auth/test-login", response_model=Token)
async def test_login(
    login_data: TestLoginRequest, service: AuthService = Depends(get_auth_service)
):
    """
    테스트 목적으로 이메일만으로 로그인합니다. (Swagger UI 테스트용)

    **Swagger UI 사용 방법**:
    1. 이 엔드포인트로 로그인하여 토큰을 받습니다.
    2. 응답에서 access_token 값을 복사합니다.
    3. 상단의 'Authorize' 버튼을 클릭하고, 'Bearer {토큰값}' 형식으로 입력합니다.
    4. 인증 완료 후 다른 API를 사용할 수 있습니다.
    """
    # 테스트 키 확인 - 간단한 보안
    if login_data.test_key != "test-login-key":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="잘못된 테스트 키입니다"
        )

    # 이메일로 사용자 찾기
    user = service.get_user_by_email(login_data.email)

    # 사용자가 없으면 에러
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="사용자를 찾을 수 없습니다"
        )

    # 비활성화된 사용자 거부
    is_active = bool(user.is_active) if user.is_active is not None else False
    if not is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="비활성화된 계정입니다"
        )

    # 액세스 토큰 생성
    token_result = service.create_access_token(user)

    # 사용 방법 안내 추가
    token_result_dict = token_result.dict()
    token_result_dict["usage_guide"] = (
        "상단의 'Authorize' 버튼을 클릭하고 'Bearer ' + access_token 값을 입력하세요"
    )

    return token_result

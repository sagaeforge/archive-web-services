from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
import requests
from jose import JWTError, jwt
from pydantic import ValidationError, EmailStr

from app.infrastructure.config.settings import settings
from app.domain.models.user import User
from app.schemas.user import UserCreate, UserResponse, TokenData, Token


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def verify_google_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Google에서 제공한 ID 토큰을 검증하고 유저 정보를 반환합니다."""
        try:
            response = requests.get(
                f"https://www.googleapis.com/oauth2/v3/tokeninfo?id_token={token}"
            )
            if response.status_code != 200:
                return None

            user_data = response.json()
            return user_data
        except Exception as e:
            print(f"Google 토큰 검증 오류: {str(e)}")
            return None

    def exchange_code_for_token(self, code: str) -> Optional[Dict[str, Any]]:
        """OAuth 인증 코드를 토큰으로 교환합니다."""
        try:
            response = requests.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "code": code,
                    "client_id": settings.GOOGLE_CLIENT_ID,
                    "client_secret": settings.GOOGLE_CLIENT_SECRET,
                    "redirect_uri": settings.GOOGLE_REDIRECT_URI,
                    "grant_type": "authorization_code",
                },
            )
            if response.status_code != 200:
                return None

            token_data = response.json()
            return token_data
        except Exception as e:
            print(f"토큰 교환 오류: {str(e)}")
            return None

    def get_google_user_info(self, access_token: str) -> Optional[Dict[str, Any]]:
        """Google 액세스 토큰을 사용하여 사용자 정보를 가져옵니다."""
        try:
            response = requests.get(
                "https://www.googleapis.com/oauth2/v2/userinfo",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if response.status_code != 200:
                return None

            user_info = response.json()
            return user_info
        except Exception as e:
            print(f"사용자 정보 조회 오류: {str(e)}")
            return None

    def get_or_create_user(self, user_info: Dict[str, Any]) -> User:
        """이메일로 사용자를 조회하거나 새로 생성합니다."""
        email = user_info.get("email")
        if not email:
            raise ValueError("이메일 정보가 없습니다")

        user = self.db.query(User).filter(User.email == email).first()

        if not user:
            # 새 사용자 생성
            user_data = UserCreate(
                email=email,
                name=user_info.get("name"),
                picture=user_info.get("picture"),
            )
            user = User(
                email=user_data.email, name=user_data.name, picture=user_data.picture
            )
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)

            # 사용자 저장소 디렉토리 생성
            self._create_user_storage_directory(user)

        return user

    def _create_user_storage_directory(self, user: User) -> None:
        """사용자 전용 파일 저장소 디렉토리를 생성합니다."""
        try:
            from app.infrastructure.storage.storage import FileStorageFactory
            from app.domain.services.storage_config_service import StorageConfigService

            # 스토리지 설정 가져오기
            config_service = StorageConfigService()
            config = config_service.get_raw_config()

            # 사용자 디렉토리 경로 생성
            base_path = config.get("base_path", "./data")
            user_dirname = user.get_storage_dirname()
            user_path = f"{base_path}/{user_dirname}"

            # 스토리지 객체 생성 후 디렉토리 생성
            storage = FileStorageFactory.create_storage(config={"base_path": base_path})
            storage.create_directory(user_dirname)

        except ImportError as e:
            # 필요한 모듈을 가져올 수 없는 경우 오류 기록
            print(f"사용자 저장소 디렉토리 생성 중 오류 발생: {str(e)}")
        except Exception as e:
            # 기타 예외 처리
            print(f"사용자 저장소 디렉토리 생성 중 오류 발생: {str(e)}")

    def create_access_token(self, user: User) -> Token:
        """인증 토큰을 생성합니다."""
        # 토큰 만료 시간 설정
        expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        expire = datetime.utcnow() + expires_delta

        # 토큰 데이터 생성
        to_encode = {"sub": str(user.email), "exp": expire}

        # JWT 토큰 생성
        encoded_jwt = jwt.encode(
            to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
        )

        # 데이터를 딕셔너리로 준비
        user_data = {}

        # User 객체를 딕셔너리로 변환 (SQLAlchemy __dict__ 사용)
        user_dict = {}
        try:
            if hasattr(user, "__dict__"):
                # __dict__ 속성을 통해 객체 데이터 가져오기
                user_dict = dict(user.__dict__)

                # SQLAlchemy 내부 속성 제거
                if "_sa_instance_state" in user_dict:
                    del user_dict["_sa_instance_state"]
        except Exception:
            pass

        # 기본값 설정
        user_data = {
            "id": 0,
            "email": "",
            "name": None,
            "picture": None,
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }

        # 딕셔너리에서 필요한 값 추출 및 타입 변환
        if "id" in user_dict and user_dict["id"] is not None:
            try:
                user_data["id"] = int(user_dict["id"])
            except (ValueError, TypeError):
                pass

        if "email" in user_dict and user_dict["email"] is not None:
            try:
                user_data["email"] = str(user_dict["email"])
            except (ValueError, TypeError):
                pass

        if "name" in user_dict and user_dict["name"] is not None:
            try:
                user_data["name"] = str(user_dict["name"])
            except (ValueError, TypeError):
                pass

        if "picture" in user_dict and user_dict["picture"] is not None:
            try:
                user_data["picture"] = str(user_dict["picture"])
            except (ValueError, TypeError):
                pass

        if "is_active" in user_dict and user_dict["is_active"] is not None:
            try:
                user_data["is_active"] = bool(user_dict["is_active"])
            except (ValueError, TypeError):
                pass

        if "created_at" in user_dict and user_dict["created_at"] is not None:
            user_data["created_at"] = user_dict["created_at"]

        if "updated_at" in user_dict and user_dict["updated_at"] is not None:
            user_data["updated_at"] = user_dict["updated_at"]

        # 사용자 정보를 포함한 토큰 객체 생성
        user_response = UserResponse(**user_data)
        token = Token(access_token=encoded_jwt, user=user_response)

        return token

    def get_current_user(self, token: str) -> Optional[User]:
        """토큰으로부터 현재 사용자를 확인합니다."""
        try:
            # 토큰 디코딩
            payload = jwt.decode(
                token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
            )

            # 토큰 데이터 추출
            email = payload.get("sub")
            exp_timestamp = payload.get("exp")

            if not email or exp_timestamp is None:
                return None

            # datetime 객체로 변환
            exp_datetime = None
            if isinstance(exp_timestamp, (int, float)):
                exp_datetime = datetime.fromtimestamp(float(exp_timestamp))
            else:
                return None

            token_data = TokenData(sub=str(email), exp=exp_datetime)

            # 만료 시간 확인
            if token_data.exp and token_data.exp < datetime.utcnow():
                return None

            # 사용자 조회
            user = self.db.query(User).filter(User.email == token_data.sub).first()
            return user
        except (JWTError, ValidationError, Exception):
            return None

    def get_user_by_email(self, email: str) -> Optional[User]:
        """이메일로 사용자를 조회합니다."""
        return self.db.query(User).filter(User.email == email).first()

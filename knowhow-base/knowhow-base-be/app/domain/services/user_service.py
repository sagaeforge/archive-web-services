from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
from sqlalchemy import update

from app.domain.models.user import User
from app.schemas.user import UserUpdate
from app.infrastructure.storage.storage import FileStorageFactory
from app.domain.services.storage_config_service import StorageConfigService


class UserService:
    """사용자 관리 서비스"""

    def __init__(self, db: Session):
        self.db = db

    def get_user_by_email(self, email: str) -> Optional[User]:
        """이메일로 사용자를 조회합니다."""
        return self.db.query(User).filter(User.email == email).first()

    def update_user(self, email: str, user_data: UserUpdate) -> Optional[User]:
        """사용자 정보를 업데이트합니다."""
        user = self.get_user_by_email(email)
        if not user:
            return None

        # 업데이트할 필드 처리
        update_data = user_data.dict(exclude_unset=True)
        for key, value in update_data.items():
            if hasattr(user, key) and value is not None:
                setattr(user, key, value)

        self.db.commit()
        self.db.refresh(user)
        return user

    def delete_user(self, email: str) -> bool:
        """사용자와 관련된 모든 데이터를 삭제합니다."""
        user = self.get_user_by_email(email)
        if not user:
            return False

        # 사용자 저장소 삭제
        self._delete_user_storage(user)

        # 사용자 정보 완전 삭제
        try:
            self.db.delete(user)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            print(f"사용자 삭제 중 오류 발생: {str(e)}")
            return False

    def _delete_user_storage(self, user: User) -> bool:
        """사용자의 개인 파일 저장소를 삭제합니다."""
        try:
            # FileStorageFactory의 정적 메서드 사용
            return FileStorageFactory.delete_user_storage(user)
        except Exception as e:
            print(f"사용자 저장소 삭제 중 오류 발생: {str(e)}")
            return False

    def list_all_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """모든 활성 사용자를 조회합니다."""
        return (
            self.db.query(User)
            .filter(User.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )

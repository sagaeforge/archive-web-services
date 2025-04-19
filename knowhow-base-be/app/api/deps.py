from typing import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.infrastructure.db.database import get_db

# 재사용 가능한 의존성 함수들
# 데이터베이스 세션 의존성은 database.py에서 임포트하여 사용

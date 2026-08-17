from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
from sqlalchemy.exc import SQLAlchemyError
import logging
from typing import Generator
import time

from app.infrastructure.config.settings import settings

logger = logging.getLogger(__name__)


# SQLAlchemy 엔진 생성 (연결 풀 설정 포함)
def create_db_engine():
    max_retries = 3
    retry_delay = 5

    for attempt in range(max_retries):
        try:
            if not settings.DATABASE_URL:
                raise ValueError("DATABASE_URL is not set")

            engine = create_engine(
                str(settings.DATABASE_URL),  # str()로 변환하여 타입 에러 해결
                poolclass=QueuePool,
                pool_size=settings.DB_POOL_SIZE,
                max_overflow=settings.DB_MAX_OVERFLOW,
                pool_timeout=settings.DB_POOL_TIMEOUT,
                pool_recycle=settings.DB_POOL_RECYCLE,
                pool_pre_ping=True,
            )
            # 연결 테스트
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))  # text()로 SQL 쿼리 래핑
            return engine
        except SQLAlchemyError as e:
            if attempt == max_retries - 1:
                logger.error(f"데이터베이스 연결 실패: {str(e)}")
                raise
            logger.warning(
                f"데이터베이스 연결 시도 {attempt + 1}/{max_retries} 실패. {retry_delay}초 후 재시도..."
            )
            time.sleep(retry_delay)


engine = create_db_engine()

# 세션 팩토리 생성
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 모든 모델의 기본 클래스
Base = declarative_base()


# 의존성 주입을 위한 함수
def get_db() -> Generator:
    """
    FastAPI 라우트에서 사용할 데이터베이스 세션을 제공하는 의존성 주입 함수
    """
    db = SessionLocal()
    try:
        yield db
    except SQLAlchemyError as e:
        logger.error(f"데이터베이스 세션 에러: {str(e)}")
        raise
    finally:
        db.close()

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging
import logging.config
from typing import List
from sqlalchemy.exc import SQLAlchemyError
from pydantic import ValidationError

from app.infrastructure.config.settings import settings
from app.api import router
from app.api.system import router as system_router
from app.infrastructure.db import Base, engine

# 로깅 설정
logging.config.dictConfig(
    {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            }
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "default",
                "stream": "ext://sys.stdout",
            }
        },
        "root": {"level": "INFO", "handlers": ["console"]},
    }
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app):
    # Startup
    logger.info(f"{settings.APP_NAME} 서버 시작")
    # 운영 환경에서는 마이그레이션 도구를 사용하므로 테이블 자동 생성 비활성화
    if settings.DEBUG:
        Base.metadata.create_all(bind=engine)
    yield
    # Shutdown
    logger.info(f"{settings.APP_NAME} 서버 종료")


# FastAPI 애플리케이션 초기화
app = FastAPI(
    title=settings.APP_NAME,
    openapi_url="/openapi.json",
    docs_url="/swagger-ui/index.html",
    redoc_url=None,
    lifespan=lifespan,
    swagger_ui_oauth2_redirect_url="/oauth2-redirect",
    swagger_ui_parameters={"persistAuthorization": True},
)

# CORS 미들웨어 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 전역 예외 핸들러
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.error(f"HTTP Exception: {exc.detail}")
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.error(f"Database error: {str(exc)}", exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "Database error occurred"})


@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    logger.error(f"Validation error: {str(exc)}")
    return JSONResponse(status_code=422, content={"detail": exc.errors()})


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500, content={"detail": "Internal server error occurred"}
    )


# 정적 파일 서빙 설정
app.mount(
    "/resources", StaticFiles(directory=settings.STATIC_RESOURCES_DIR), name="resources"
)
app.mount("/static", StaticFiles(directory=settings.STATIC_FILES_DIR), name="static")


# 루트 경로 핸들러
@app.get("/", include_in_schema=False)
async def root():
    """
    루트 경로에서 API 문서로 리다이렉트
    """
    return RedirectResponse(url="/docs")


app.include_router(system_router)
app.include_router(router)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.DEBUG,
    )

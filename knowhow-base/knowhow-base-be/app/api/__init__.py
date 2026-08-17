from fastapi import APIRouter
from app.api.v1 import v1_router
from app.api.system import router as system_router

# API 라우터 (비즈니스 로직용)
router = APIRouter(prefix="/api")
router.include_router(v1_router)
router.include_router(system_router)

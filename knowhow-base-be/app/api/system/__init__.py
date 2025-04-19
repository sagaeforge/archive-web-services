from fastapi import APIRouter
from app.api.system import health, system

router = APIRouter(tags=["system"])  # 모든 시스템 관련 엔드포인트에 system 태그 적용

# 시스템 라우터 등록
router.include_router(health.router)
router.include_router(system.router)

from fastapi import APIRouter
from app.api.v1.controllers import item_controller

v1_router = APIRouter(prefix="/v1")

# API 라우터 등록
v1_router.include_router(item_controller.router, prefix="", tags=["items"])

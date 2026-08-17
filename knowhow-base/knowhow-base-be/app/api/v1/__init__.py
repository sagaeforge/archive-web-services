from fastapi import APIRouter
from app.api.v1.controllers import (
    item_controller,
    markdown_controller,
    user_controller,
    upload_controller,
    auth_controller,
)

v1_router = APIRouter(prefix="/v1")

# API 라우터 등록
v1_router.include_router(item_controller.router, prefix="", tags=["items"])
v1_router.include_router(markdown_controller.router, prefix="", tags=["markdown"])
v1_router.include_router(user_controller.router, prefix="", tags=["users"])
v1_router.include_router(upload_controller.router, prefix="", tags=["upload"])
v1_router.include_router(auth_controller.router, prefix="", tags=["auth"])

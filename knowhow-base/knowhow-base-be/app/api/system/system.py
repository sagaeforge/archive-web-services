from fastapi import APIRouter
from fastapi.responses import RedirectResponse
from app.infrastructure.config.settings import settings

router = APIRouter()


@router.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return RedirectResponse(url="/api/static/favicon.ico")


@router.get("/robots.txt", include_in_schema=False)
async def robots():
    return RedirectResponse(url="/api/static/robots.txt")

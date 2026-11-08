from fastapi import APIRouter

from app.api.v1.endpoints import content, health, quotes

router = APIRouter()
router.include_router(health.router)
router.include_router(content.router)
router.include_router(quotes.router)

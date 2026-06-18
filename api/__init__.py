from fastapi import APIRouter

from .dashboard import router as dashboard_router
from .search import router as search_router
from .license import router as license_router
from .db import router as db_router

router = APIRouter()
router.include_router(dashboard_router)
router.include_router(search_router)
router.include_router(license_router)
router.include_router(db_router)

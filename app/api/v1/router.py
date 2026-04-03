from fastapi import APIRouter, Depends
from app.core.config import settings

from app.api.v1.routes.users import router as user_route
from app.api.v1.routes.auth import router as auth_route

router = APIRouter()

router.include_router(user_route, prefix="/api", tags=["User"])
router.include_router(auth_route, prefix="/api", tags=["Auth"])





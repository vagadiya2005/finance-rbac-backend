from fastapi import APIRouter

from app.api.v1.routes.auth import router as auth_route
from app.api.v1.routes.users import router as user_route
from app.api.v1.routes.finance_record import router as finance_record_route
router = APIRouter()

router.include_router(auth_route, prefix="/api", tags=["Auth"])
router.include_router(user_route, prefix="/api", tags=["User"])
router.include_router(finance_record_route, prefix="/api", tags=["Finance Records"])






from fastapi import APIRouter

from app.api.v1.routes.auth import router as auth_route
from app.api.v1.routes.users import router as user_route
from app.api.v1.routes.finance_record import router as finance_record_route
from app.api.v1.routes.dashboard import router as dashboard_route
from app.api.v1.routes.audit_logs import router as audit_log_route

router = APIRouter()

router.include_router(auth_route,         prefix="/api/v1/auth",        tags=["Auth"])
router.include_router(user_route,         prefix="/api/v1/user",        tags=["User"])
router.include_router(finance_record_route, prefix="/api/v1/record",    tags=["Finance Records"])
router.include_router(dashboard_route,    prefix="/api/v1/dashboard",   tags=["Dashboard"])
router.include_router(audit_log_route,    prefix="/api/v1/audit-logs",  tags=["Audit Logs"])

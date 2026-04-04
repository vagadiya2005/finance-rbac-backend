from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.dependencies.auth import get_current_user, require_permission
from app.models.user import User
from app.schemas.dashboard import (
    SummaryResponse,
    CategoryWiseResponse,
    TrendResponse,
    RecentActivityResponse,
)
from app.services.dashboard_service import DashBoardService

router = APIRouter()


def _is_admin(user: User) -> bool:
    return user.role and user.role.name == "Admin"


@router.get(
    "/summary",
    response_model=SummaryResponse,
    summary="Financial summary",
    description="Returns total income, total expense, and net balance. Admins see all users' data; others see their own.",
    dependencies=[Depends(require_permission("view_analytics"))],
)
def get_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = DashBoardService(db)
    return service.get_summary(current_user, is_admin=_is_admin(current_user))


@router.get(
    "/category-wise",
    response_model=CategoryWiseResponse,
    summary="Spending by category",
    description="Breaks down income and expenses by category. Admins see system-wide data.",
    dependencies=[Depends(require_permission("view_analytics"))],
)
def get_category_wise(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = DashBoardService(db)
    return service.get_category_wise(current_user, is_admin=_is_admin(current_user))


@router.get(
    "/trends",
    response_model=TrendResponse,
    summary="Monthly income and expense trends",
    description="Shows income vs expense by month. Useful for spotting financial patterns over time.",
    dependencies=[Depends(require_permission("view_analytics"))],
)
def get_trends(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = DashBoardService(db)
    return service.get_trends(current_user, is_admin=_is_admin(current_user))


@router.get(
    "/recent-activity",
    response_model=RecentActivityResponse,
    summary="Recent transactions",
    description="Returns the most recent financial records, ordered by date. Defaults to last 10.",
    dependencies=[Depends(require_permission("read_record"))],
)
def get_recent_activity(
    limit: int = Query(default=10, ge=1, le=50, description="Number of records to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = DashBoardService(db)
    return service.get_recent_activity(
        current_user, limit=limit, is_admin=_is_admin(current_user)
    )

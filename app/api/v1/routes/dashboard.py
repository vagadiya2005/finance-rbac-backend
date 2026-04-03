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
    summary="Overall financial summary",
    description=(
        "Returns total income, total expense, and net balance. "
        "Computed via SQL SUM — no Python-level iteration. "
        "Requires 'view_analytics' permission."
    ),
    dependencies=[Depends(require_permission("view_analytics"))],
)
def get_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = DashBoardService(db)
    return  service.get_summary(current_user, is_admin=_is_admin(current_user))


@router.get(
    "/category-wise",
    response_model=CategoryWiseResponse,
    summary="Category-wise breakdown",
    description="SQL GROUP BY on category and record type.",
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
    summary="Monthly income/expense trends",
    description="SQL GROUP BY year and month using EXTRACT().",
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
    summary="Recent financial activity",
    description="Returns the most recent N records ordered by creation time.",
    dependencies=[Depends(require_permission("read_record"))],
)
def get_recent_activity(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = DashBoardService(db)
    return service.get_recent_activity(
        current_user, limit=limit, is_admin=_is_admin(current_user)
    )

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.limiter import limiter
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
    description="""
Returns a high-level snapshot of the user's financial activity: total income, total expenses, net balance, and record count.

Admins get a system-wide summary across all users. Everyone else sees only their own numbers.

This is a good first endpoint to call when building a dashboard home screen.

> **Rate limited:** 20 requests per minute.
""",
    dependencies=[Depends(require_permission("view_analytics"))],
)
@limiter.limit("20/minute")
def get_summary(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = DashBoardService(db)
    return service.get_summary(current_user, is_admin=_is_admin(current_user))


@router.get(
    "/category-wise",
    response_model=CategoryWiseResponse,
    summary="Spending by category",
    description="""
Groups all financial records by category and type (income/expense), returning the total amount and record count for each group.

For example, if you have 5 salary entries totalling ₹50,000 and 3 rent entries totalling ₹30,000, you'll see both as separate rows.

Useful for building pie charts or category breakdowns on a dashboard. Admins see data for all users.

> **Rate limited:** 20 requests per minute.
""",
    dependencies=[Depends(require_permission("view_analytics"))],
)
@limiter.limit("20/minute")
def get_category_wise(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = DashBoardService(db)
    return service.get_category_wise(current_user, is_admin=_is_admin(current_user))


@router.get(
    "/trends",
    response_model=TrendResponse,
    summary="Monthly income and expense trends",
    description="""
Returns a month-by-month breakdown of income, expenses, and net balance.

Each item in the response covers one calendar month, making it easy to render a line chart or bar graph showing financial trends over time.

Admins get trends for all users combined. Others see only their own history.

> **Rate limited:** 20 requests per minute.
""",
    dependencies=[Depends(require_permission("view_analytics"))],
)
@limiter.limit("20/minute")
def get_trends(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = DashBoardService(db)
    return service.get_trends(current_user, is_admin=_is_admin(current_user))


@router.get(
    "/recent-activity",
    response_model=RecentActivityResponse,
    summary="Recent transactions",
    description="""
Returns the most recently created financial records, ordered by creation date (newest first).

Use `limit` to control how many records come back — default is 10, max is 50. Good for a "recent activity" feed on a dashboard.

Admins see the most recent records across all users. Everyone else sees only their own.

> **Rate limited:** 20 requests per minute.
""",
    dependencies=[Depends(require_permission("read_record"))],
)
@limiter.limit("20/minute")
def get_recent_activity(
    request: Request,
    limit: int = Query(
        default=10,
        ge=1,
        le=50,
        description="How many recent records to return (max 50)",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = DashBoardService(db)
    return service.get_recent_activity(
        current_user, limit=limit, is_admin=_is_admin(current_user)
    )

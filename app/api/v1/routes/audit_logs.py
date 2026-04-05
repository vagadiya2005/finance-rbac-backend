from typing import Optional, List

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.limiter import limiter
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.audit_log import AuditLogListResponse, AuditEntity, AuditAction
from app.services.audit_log_service import AuditLogService

router = APIRouter()


@router.get(
    "/",
    response_model=AuditLogListResponse,
    summary="List audit logs",
    description="""
Returns a paginated list of system activity logs — every significant action (login, record creation, user management, etc.) is recorded here.

**Access by role:**
- **Admin** — can see all logs across all users. All filter parameters work as expected.
- **Analyst** — can only see their own activity. The `user_id` filter is silently ignored and always set to their own ID.
- **Viewer** — no access. Returns `403 Forbidden`.

**Available filters:**
- `user_id` — filter logs for a specific user (Admin only)
- `entity` — pick from the dropdown: `User` or `FinancialRecord`
- `action` — pick from the dropdown: e.g. `LOGIN`, `CREATE_USER`, `SOFT_DELETE`
- `ip_address` — partial match on the IP address that made the request

All filters are optional. Without any filters, you get the latest logs ordered by time (newest first).

> **Rate limited:** 10 requests per minute due to the sensitive nature of this data.
""",
)
@limiter.limit("10/minute")
def list_audit_logs(
    request: Request,
    user_id: Optional[str] = Query(
        default=None,
        description="Filter by user ID. Admins only — Analysts always see their own logs regardless.",
    ),
    entity: Optional[AuditEntity] = Query(
        default=None,
        description="Filter by the type of object that was affected (User or FinancialRecord)",
    ),
    action: Optional[AuditAction] = Query(
        default=None,
        description="Filter by the action that was performed (e.g. LOGIN, CREATE_USER)",
    ),
    ip_address: Optional[str] = Query(
        default=None,
        description="Partial IP address to search for (e.g. '192.168' matches all IPs in that subnet)",
    ),
    limit: int = Query(default=10, ge=1, le=100, description="Number of logs per page"),
    offset: int = Query(
        default=0, ge=0, description="Number of logs to skip for pagination"
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = AuditLogService(db)
    return service.list_logs(
        current_user=current_user,
        limit=limit,
        offset=offset,
        user_id=user_id,
        entity=entity.value if entity else None,
        action=action.value if action else None,
        ip_address=ip_address,
    )


@router.get(
    "/entities",
    response_model=List[str],
    summary="Get available entity types",
    description="""
Returns the list of distinct entity types that appear in the audit logs. Useful for populating a filter dropdown on a frontend.

Admins get values from all logs. Analysts only see entity types from their own activity. Viewers get `403`.

> **Rate limited:** 10 requests per minute.
""",
)
@limiter.limit("10/minute")
def get_entities(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = AuditLogService(db)
    return service.get_entities(current_user=current_user)


@router.get(
    "/actions",
    response_model=List[str],
    summary="Get available action types",
    description="""
Returns the list of distinct action types recorded in the audit logs. Useful for populating a filter dropdown on a frontend.

Admins get values from all logs. Analysts only see actions from their own activity. Viewers get `403`.

> **Rate limited:** 10 requests per minute.
""",
)
@limiter.limit("10/minute")
def get_actions(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = AuditLogService(db)
    return service.get_actions(current_user=current_user)

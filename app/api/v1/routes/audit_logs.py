from typing import Optional, List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.audit_log import AuditLogListResponse, AuditEntity, AuditAction
from app.services.audit_log_service import AuditLogService

router = APIRouter()


@router.get(
    "/",
    response_model=AuditLogListResponse,
    summary="Get audit logs",
    description=(
        "Returns audit logs with filtering support.\n\n"
        "- **Admin** → can view all logs; all filter params are honoured.\n"
        "- **Analyst** → can view only their own logs; `user_id` param is ignored "
        "and always forced to the caller's own ID.\n"
        "- **Viewer** → access denied (403 Forbidden)."
    ),
)
def list_audit_logs(
    user_id: Optional[str] = Query(
        default=None,
        description="Filter by user ID (Admin only — ignored for Analysts)",
    ),
    entity: Optional[AuditEntity] = Query(
        default=None,
        description="Filter by entity type",
    ),
    action: Optional[AuditAction] = Query(
        default=None,
        description="Filter by action type",
    ),
    ip_address: Optional[str] = Query(
        default=None,
        description="Partial, case-insensitive IP address filter",
    ),
    limit: int = Query(default=10, ge=1, le=100, description="Page size"),
    offset: int = Query(default=0, ge=0, description="Records to skip"),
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
    summary="Get distinct entity types",
    description=(
        "Returns all distinct entity names present in audit logs.\n\n"
        "- **Admin** → values from all logs.\n"
        "- **Analyst** → values from their own logs only.\n"
        "- **Viewer** → 403 Forbidden."
    ),
)
def get_entities(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = AuditLogService(db)
    return service.get_entities(current_user=current_user)


@router.get(
    "/actions",
    response_model=List[str],
    summary="Get distinct action types",
    description=(
        "Returns all distinct action names present in audit logs.\n\n"
        "- **Admin** → values from all logs.\n"
        "- **Analyst** → values from their own logs only.\n"
        "- **Viewer** → 403 Forbidden."
    ),
)
def get_actions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = AuditLogService(db)
    return service.get_actions(current_user=current_user)

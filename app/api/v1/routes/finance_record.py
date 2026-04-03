from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.core.database import get_db
from app.dependencies.auth import get_current_user, require_permission
from app.models.user import User
from app.schemas.financial_record import (
    RecordCreate,
    RecordUpdate,
    RecordResponse,
    RecordListResponse,
    RecordFilters,
    RecordTypeEnum,
)
from app.services.finance_record_service import FinancialRecordService

router = APIRouter()


def _is_admin(user: User) -> bool:
    """Helper: check if user's role is Admin (by role name via eager-loaded role)."""
    return user.role and user.role.name == "Admin"


@router.post(
    "",
    response_model=RecordResponse,
    status_code=201,
    summary="Create a financial record",
    description="Creates a new income or expense record for the authenticated user.",
    dependencies=[Depends(require_permission("create_record"))],
)
def create_record(
    data: RecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = FinancialRecordService(db)
    record = service.create_record(data=data, current_user=current_user)
    return RecordResponse.model_validate(record)


@router.get(
    "",
    response_model=RecordListResponse,
    summary="List financial records with filters",
    description=(
        "Returns paginated records. Admins see all records; "
        "Viewers/Analysts see only their own."
    ),
    dependencies=[Depends(require_permission("read_record"))],
)
def list_records(
    date_from: Optional[date] = Query(
        None,
        description="Start date (YYYY-MM-DD)",
        examples="2026-04-01"
    ),
    date_to: Optional[date] = Query(
        None,
        description="End date (YYYY-MM-DD)",
        examples="2026-04-10"
    ),
    category: Optional[str] = Query(None),
    type: Optional[RecordTypeEnum] = Query(None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    filters = RecordFilters(
        date_from=date_from,
        date_to=date_to,
        category=category,
        type=type,
        limit=limit,
        offset=offset,
    )
    service = FinancialRecordService(db)
    return service.get_records(filters=filters, current_user=current_user, is_admin=_is_admin(current_user))


@router.get(
    "/{record_id}",
    response_model=RecordResponse,
    summary="Get a single record by ID",
    dependencies=[Depends(require_permission("read_record"))],
)
def get_record(
    record_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = FinancialRecordService(db)
    record = service.get_record_by_id(
        record_id=record_id, current_user=current_user, is_admin=_is_admin(current_user)
    )
    return RecordResponse.model_validate(record)


@router.patch(
    "/update/{record_id}",
    response_model=RecordResponse,
    summary="Update a financial record",
)
def update_record(
    record_id: str,
    data: RecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("update_record")),  # ✅ FIX
):
    print("---inside function----")
    service = FinancialRecordService(db)
    record = service.update_record(
        record_id=record_id,
        data=data,
        current_user=current_user,
        is_admin=_is_admin(current_user),
    )
    return RecordResponse.model_validate(record)

@router.patch(
    "/delete/{record_id}",
    summary="Soft delete a financial record",
    description="Marks the record as deleted without removing it from the database.",
    dependencies=[Depends(require_permission("delete_record"))],
)
def delete_record(
    record_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = FinancialRecordService(db)
    return service.delete_record(
        record_id=record_id, current_user=current_user, is_admin=_is_admin(current_user)
    )

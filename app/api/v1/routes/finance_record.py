from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.core.database import get_db
from app.core.limiter import limiter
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
    return user.role and user.role.name == "Admin"


@router.post(
    "",
    response_model=RecordResponse,
    status_code=201,
    summary="Create a financial record",
    description="""
Adds a new income or expense entry linked to the authenticated user.

The `amount` must be a positive number. The `type` field is either `income` or `expense`. Use `category` to group records (e.g. "Salary", "Rent", "Freelance").

This endpoint is available to **Analysts** and **Admins**. Viewers do not have write access.

> **Rate limited:** 20 requests per minute to ensure fair usage.
""",
    dependencies=[Depends(require_permission("create_record"))],
)
@limiter.limit("20/minute")
def create_record(
    request: Request,
    data: RecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = FinancialRecordService(db)
    record = service.create_record(
        data=data, current_user=current_user, ip=request.client.host
    )
    return RecordResponse.model_validate(record)


@router.get(
    "",
    response_model=RecordListResponse,
    summary="List financial records",
    description="""
Returns a paginated list of financial records with optional filters.

**Data scoping by role:**
- Viewers and Analysts see only their own records.
- Admins see all records across all users.

**Available filters:**
- `date_from` / `date_to` — narrow by date range (format: `YYYY-MM-DD`)
- `category` — exact match on category name (e.g. "Salary")
- `type` — filter by `income` or `expense`

Results are paginated. Use `limit` and `offset` to navigate large datasets.

> **Rate limited:** 20 requests per minute to ensure fair usage.
""",
    dependencies=[Depends(require_permission("read_record"))],
)
@limiter.limit("20/minute")
def list_records(
    request: Request,
    date_from: Optional[date] = Query(
        None, description="Start of date range (YYYY-MM-DD)"
    ),
    date_to: Optional[date] = Query(None, description="End of date range (YYYY-MM-DD)"),
    category: Optional[str] = Query(None, description="Filter by category name"),
    type: Optional[RecordTypeEnum] = Query(
        None, description="Filter by type: income or expense"
    ),
    limit: int = Query(default=20, ge=1, le=100, description="Results per page"),
    offset: int = Query(default=0, ge=0, description="Results to skip"),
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
    return service.get_records(
        filters=filters, current_user=current_user, is_admin=_is_admin(current_user)
    )


@router.get(
    "/{record_id}",
    response_model=RecordResponse,
    summary="Get a record by ID",
    description="""
Fetches a single financial record by its ID.

Viewers and Analysts can only access their own records — if you try to fetch someone else's record, you'll get a `404`. Admins can fetch any record regardless of who created it.

> **Rate limited:** 20 requests per minute.
""",
    dependencies=[Depends(require_permission("read_record"))],
)
@limiter.limit("20/minute")
def get_record(
    request: Request,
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
    description="""
Updates one or more fields on an existing record. All fields in the request body are optional.

Analysts can only update their own records. Admins can update any record. Viewers do not have update access.

Only send the fields you want to change — untouched fields stay as they are.

> **Rate limited:** 20 requests per minute.
""",
)
@limiter.limit("20/minute")
def update_record(
    request: Request,
    record_id: str,
    data: RecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("update_record")),
):
    service = FinancialRecordService(db)
    record = service.update_record(
        record_id=record_id,
        data=data,
        current_user=current_user,
        is_admin=_is_admin(current_user),
        ip=request.client.host,
    )
    return RecordResponse.model_validate(record)


@router.patch(
    "/delete/{record_id}",
    summary="Delete a financial record",
    description="""
Soft-deletes the record by setting a `deleted_at` timestamp. The data is never physically removed from the database.

This is intentional — financial records need to be kept for audit purposes. A deleted record won't appear in standard list results, but it remains in the database for traceability.

Admins can delete any record. Analysts can only delete their own.

> **Rate limited:** 20 requests per minute.
""",
    dependencies=[Depends(require_permission("delete_record"))],
)
@limiter.limit("20/minute")
def delete_record(
    request: Request,
    record_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = FinancialRecordService(db)
    return service.delete_record(
        record_id=record_id,
        current_user=current_user,
        is_admin=_is_admin(current_user),
        ip=request.client.host,
    )

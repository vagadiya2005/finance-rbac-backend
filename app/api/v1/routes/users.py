from typing import Optional

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.limiter import limiter
from app.dependencies.auth import get_current_user, require_permission
from app.models.user import User
from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserListResponse,
    UserRole,
)
from app.services.user_service import UserService

router = APIRouter()


@router.post(
    "/create",
    response_model=UserResponse,
    status_code=201,
    summary="Create a user",
    description="""
Creates a new user account with the given role. Only Admins can use this.

This is how you provision accounts for your team — set the role to `Viewer`, `Analyst`, or `Admin` depending on what level of access the person needs. The password is hashed before storage and the role is resolved by name from the database.

If the email is already taken, you'll get a `409` conflict response.

> **Rate limited:** 20 requests per minute.
""",
    dependencies=[Depends(require_permission("manage_users"))],
)
@limiter.limit("20/minute")
def create_user(
    request: Request,
    data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = UserService(db)
    user = service.create_user(data, admin_id=current_user.id, ip=request.client.host)
    return UserResponse.model_validate(user)


@router.get(
    "/",
    response_model=UserListResponse,
    summary="List users",
    description="""
Returns a paginated list of all users in the system. Only Admins can access this.

You can narrow the results using the optional filters:
- **email** — partial match, case-insensitive. For example, `email=alice` will match `alice@company.com`.
- **role** — pick from the dropdown to filter by a specific role (Viewer, Analyst, Admin).

Use `limit` and `offset` to page through results. Default page size is 10.

> **Rate limited:** 20 requests per minute.
""",
    dependencies=[Depends(require_permission("manage_users"))],
)
@limiter.limit("20/minute")
def list_users(
    request: Request,
    email: Optional[str] = Query(
        default=None, description="Partial email search (case-insensitive)"
    ),
    role: Optional[UserRole] = Query(default=None, description="Filter by role"),
    limit: int = Query(
        default=10, ge=1, le=100, description="Number of results per page"
    ),
    offset: int = Query(default=0, ge=0, description="Number of results to skip"),
    db: Session = Depends(get_db),
):
    service = UserService(db)
    return service.list_all_users(
        limit=limit,
        offset=offset,
        email=email,
        role=role.value if role else None,
    )


@router.patch(
    "/update/{user_id}",
    response_model=UserResponse,
    summary="Update a user",
    description="""
Updates one or more fields on an existing user. Only Admins can do this.

You can change the user's name, email, role, or toggle their active status. All fields are optional — only send what you want to change.

Changing a user's role takes effect immediately on their next request, since roles are loaded fresh from the database on every API call (not cached in the token).

> **Rate limited:** 20 requests per minute.
""",
    dependencies=[Depends(require_permission("manage_users"))],
)
@limiter.limit("20/minute")
def update_user(
    request: Request,
    user_id: str,
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = UserService(db)
    user = service.update_user(
        user_id, data, admin_id=current_user.id, ip=request.client.host
    )
    return UserResponse.model_validate(user)


@router.patch(
    "/delete/{user_id}",
    summary="Deactivate a user",
    description="""
Marks the user as inactive — this is a soft delete, meaning their data stays intact in the database.

A deactivated user will get a `403` error if they try to log in. Their records and audit history are untouched. Only Admins can do this, and the action is recorded in the audit log.

> **Rate limited:** 20 requests per minute.
""",
    dependencies=[Depends(require_permission("manage_users"))],
)
@limiter.limit("20/minute")
def delete_user(
    request: Request,
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = UserService(db)
    return service.soft_delete_user(
        user_id, admin_id=current_user.id, ip=request.client.host
    )

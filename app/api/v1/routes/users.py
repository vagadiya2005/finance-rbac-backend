from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import get_current_user, require_permission
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserListResponse, UserRole
from app.services.user_service import UserService

router = APIRouter()


@router.post(
    "/create",
    response_model=UserResponse,
    status_code=201,
    summary="Create a user",
    description="Creates a new user with the specified role. Admin only.",
    dependencies=[Depends(require_permission("manage_users"))],
)
def create_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = UserService(db)
    user = service.create_user(data, admin_id=current_user.id)
    return UserResponse.model_validate(user)


@router.get(
    "/",
    response_model=UserListResponse,
    summary="List users",
    description="Returns a paginated list of users. Filter by email (partial match) or role. Admin only.",
    dependencies=[Depends(require_permission("manage_users"))],
)
def list_users(
    email: Optional[str] = Query(default=None, description="Partial email search"),
    role: Optional[UserRole] = Query(default=None, description="Filter by role"),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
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
    description="Updates a user's name, email, role, or active status. Admin only.",
    dependencies=[Depends(require_permission("manage_users"))],
)
def update_user(
    user_id: str,
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = UserService(db)
    user = service.update_user(user_id, data, admin_id=current_user.id)
    return UserResponse.model_validate(user)


@router.patch(
    "/delete/{user_id}",
    summary="Deactivate a user",
    description="Deactivates a user account (soft delete — data is kept). Admin only.",
    dependencies=[Depends(require_permission("manage_users"))],
)
def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = UserService(db)
    return service.soft_delete_user(user_id, admin_id=current_user.id)

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.auth import RegisterRequest, LoginRequest, LoginResponse
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService

router = APIRouter()

@router.post(
    "/register",
    response_model=LoginResponse,
    status_code=201,
    summary="Register a new user",
    description="Creates a new user account and returns a JWT access token.",
)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.register_user(data=data)


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Authenticate and get JWT token",
    description=(
        "Validates credentials and returns a JWT. "
        "The token payload contains ONLY user_id — roles are fetched from DB on each request."
    ),
)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.login(data=data)

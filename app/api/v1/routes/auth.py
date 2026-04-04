from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.auth import RegisterRequest, LoginRequest, LoginResponse
from app.services.auth_service import AuthService

router = APIRouter()


@router.post(
    "/register",
    response_model=LoginResponse,
    status_code=201,
    summary="Register a new user",
    description="Creates a new account and returns a JWT token. Default role is Viewer unless specified.",
)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.register_user(data=data)


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Login and get a token",
    description="Verifies credentials and returns a JWT token. Use this token as a Bearer header on all protected endpoints.",
)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.login(data=data)

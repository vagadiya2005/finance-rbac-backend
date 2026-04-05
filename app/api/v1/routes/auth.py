from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.limiter import limiter
from app.schemas.auth import RegisterRequest, LoginRequest, LoginResponse
from app.services.auth_service import AuthService

router = APIRouter()


@router.post(
    "/register",
    response_model=LoginResponse,
    status_code=201,
    summary="Register a new user",
    description="""
Creates a new user account and immediately returns a JWT token so you can start making requests right away.

The `role_name` field is optional — it defaults to **Viewer** if you leave it out. You can set it to `Analyst` or `Admin` during registration if you need higher access for testing.

The returned `access_token` should be passed as a `Bearer` token in the `Authorization` header on all protected endpoints.

> **Rate limited:** 5 requests per minute per IP to prevent automated abuse.
""",
)
@limiter.limit("5/minute")
def register(request: Request, data: RegisterRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.register_user(data=data, ip=request.client.host)


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Login and get a token",
    description="""
Verifies the provided email and password, and returns a JWT access token on success.

Copy the `access_token` from the response and use it as `Bearer <token>` in the `Authorization` header to access all protected APIs.

If the account is inactive or the credentials are wrong, you'll get a `401` response.

> **Rate limited:** 5 requests per minute per IP to prevent brute-force attacks.
""",
)
@limiter.limit("5/minute")
def login(request: Request, data: LoginRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.login(data=data, ip=request.client.host)

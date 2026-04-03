from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.core.security import hash_password, verify_password, create_access_token
from app.core.config import settings
from app.models.user import User
from app.repositories.user_repo import UserRepository, RoleRepository
from app.repositories.audit_log_repo import AuditLogRepository
from app.schemas.auth import RegisterRequest, LoginRequest, LoginResponse
from app.models.audit_log import AuditLog
from app.core.transaction import transaction
from app.utils.id import generate_id
from app.utils.timezone import utc_now


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self._user_repo = None
        self._role_repo = None
        self._audit_repo = None
 
    @property
    def user_repo(self):
        if self._user_repo is None:
            self._user_repo = UserRepository(db=self.db)
        return self._user_repo

    @property
    def role_repo(self):
        if self._role_repo is None:
            self._role_repo = RoleRepository(db=self.db)
        return self._role_repo

    @property
    def audit_repo(self):
        if self._audit_repo is None:
            self._audit_repo = AuditLogRepository(db=self.db)
        return self._audit_repo

    def register_user(self, data: RegisterRequest) -> dict:
        """Register a new user and return a JWT token immediately."""
        # Check email uniqueness
        existing = self.user_repo.get_user_by_email(email=data.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"error": "Email already registered", "details": data.email},
            )

        # Resolve role — default to Viewer if not found
        role = self.role_repo.get_role_by_name(name=data.role_name)
        if not role:
            role = self.role_repo.get_role_by_name(name="Viewer")
        if not role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"error": "Default role not found", "details": "Seed the database first"},
            )

        # Hash password — bcrypt with configurable rounds
        user = User(
            id=generate_id(),
            name=data.name,
            email=data.email.lower(),
            password_hash=hash_password(data.password),
            role_id=role.id,
            is_active=True,
            created_at = utc_now(),
            updated_at = utc_now(),
        )

        audit_log = AuditLog(
                id=generate_id(),
                user_id=user.id,
                action="REGISTER",
                entity="User",
                entity_id=user.id,
                details=f"User registered with role: {role.name}",
                timestamp=user.created_at,
            )

        with transaction(db=self.db):
            user = self.user_repo.create_user(user=user)

            # Emit access token containing ONLY user_id
            token = create_access_token(user_id=user.id)

            self.audit_repo.create_audit_log(audit_log=audit_log)

        logger.info(f"New user registered: {user.email} | role={role.name}")

        return {
            "access_token": token,
            "token_type": "bearer",
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

    def login(self, data: LoginRequest) -> dict:
        user =  self.user_repo.get_user_by_email(email=data.email.lower())
        print(user)
        if not user: 
            raise HTTPException(  
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": "Invalid credentials"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"error": "Account is deactivated"},
            )

        if not verify_password(data.password, user.password_hash):
            logger.warning(f"Failed login attempt for: {data.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": "Invalid credentials"},
            )

        token = create_access_token(str(user.id))
        
        audit_log = AuditLog(
            id=generate_id(),
            user_id=user.id,
            action="LOGIN",
            entity="User",
            entity_id=str(user.id),
            details="User logged in",
            timestamp=utc_now(),
     
        )

        with transaction(db=self.db):
            self.audit_repo.create_audit_log(audit_log=audit_log)

        logger.info(f"User logged in: {user.email}")

        return {
            "access_token": token,
            "token_type": "bearer",
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

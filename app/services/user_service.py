from typing import Optional
from loguru import logger
from app.core.security import hash_password
from app.models.user import User
from app.models.audit_log import AuditLog
from app.repositories.user_repo import UserRepository
from app.repositories.role_repo import RoleRepository
from app.repositories.audit_log_repo import AuditLogRepository
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserListResponse
from app.core.transaction import transaction
from app.utils.id import generate_id
from app.utils.timezone import utc_now
from app.values.constants import AuditAction, AuditEntity
from app.exceptions.exceptions import (
    NotFoundException,
    InvalidInputException,
    AlreadyExistsException,
)


class UserService:
    def __init__(self, db):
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

    def create_user(self, data: UserCreate, admin_id: str, ip: Optional[str]) -> User:
        existing = self.user_repo.get_user_by_email(email=data.email)
        if existing:
            raise AlreadyExistsException(resource="Email", field=f"{data.email}")

        role = self.role_repo.get_role_by_name(name=data.role_name)
        if not role:
            raise NotFoundException(resource="Role", identifier=f"{data.role_name}")

        user = User(
            id=generate_id(),
            name=data.name,
            email=data.email.lower(),
            password_hash=hash_password(data.password),
            role_id=role.id,
            is_active=True,
            created_at=utc_now(),
            updated_at=utc_now(),
        )

        audit_log = AuditLog(
            id=generate_id(),
            user_id=admin_id,
            action=AuditAction.CreateUser.value,
            entity=AuditEntity.User.value,
            entity_id=str(user.id),
            details=f"Admin created user with role: {role.name}",
            timestamp=user.created_at,
            ip_address=ip,
        )

        with transaction(db=self.db):
            user = self.user_repo.create_user(user=user)
            self.audit_repo.create_audit_log(audit_log=audit_log)

        logger.info(f"Admin {admin_id} created user {user.email}")
        return user

    def list_all_users(
        self,
        limit: int,
        offset: int,
        email: Optional[str] = None,
        role: Optional[str] = None,
    ) -> UserListResponse:
        users = self.user_repo.list_users(
            limit=limit, offset=offset, email=email, role=role
        )
        total = self.user_repo.conut_users(email=email, role=role)
        return UserListResponse(
            total=total,
            limit=limit,
            offset=offset,
            items=[UserResponse.model_validate(u) for u in users],
        )

    def update_user(
        self,
        user_id: str,
        data: UserUpdate,
        admin_id: str,
        ip: Optional[str],
    ) -> User:
        user = self.user_repo.get_user_by_id(user_id=user_id)
        if not user:
            raise NotFoundException(resource="User", identifier=f"{user_id}")

        if data.role_name:
            role = self.role_repo.get_role_by_name(name=data.role_name)
            if not role:
                raise InvalidInputException(details="Role is not valid.")

        with transaction(db=self.db):
            user = self.user_repo.update_user(payload=data, user=user, role_id=role.id)

            audit_log = AuditLog(
                id=generate_id(),
                user_id=admin_id,
                action=AuditAction.UpdateUser.value,
                entity=AuditEntity.User.value,
                entity_id=str(user_id),
                timestamp=utc_now(),
                ip_address=ip,
            )

            self.audit_repo.create_audit_log(audit_log=audit_log)

        logger.info(f"Admin {admin_id} updated user {user_id}")
        return user

    def soft_delete_user(self, user_id: str, admin_id: str, ip: Optional[str]) -> dict:
        user = self.user_repo.get_user_by_id(user_id=user_id)
        if not user:
            raise NotFoundException(resource="User", identifier=f"{user_id}")

        data = UserUpdate(
            is_active=False,
        )

        with transaction(db=self.db):
            self.user_repo.update_user(user=user, payload=data)

            audit_log = AuditLog(
                id=generate_id(),
                user_id=admin_id,
                action=AuditAction.DeactivateUser.value,
                entity=AuditEntity.User.value,
                entity_id=str(user_id),
                timestamp=utc_now(),
                ip_address=ip,
            )

            self.audit_repo.create_audit_log(audit_log=audit_log)

        logger.info(f"Admin {admin_id} deactivated user {user_id}")
        return {"message": "User deactivated successfully"}

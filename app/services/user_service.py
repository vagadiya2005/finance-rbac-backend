from fastapi import HTTPException, status
from loguru import logger
from app.core.security import hash_password
from app.models.user import User
from app.models.audit_log import AuditLog
from app.repositories.user_repo import UserRepository, RoleRepository
from app.repositories.audit_log_repo import AuditLogRepository
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserListResponse
from app.core.transaction import transaction
from app.utils.id import generate_id
from app.utils.timezone import utc_now

class UserService:

    def __init__(self, db):
        self.db = db
        # self.user_repo = UserRepository(db)
        # self.role_repo = RoleRepository(db)
        # self.audit_repo = AuditLogRepository(db)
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



    def create_user(self, data: UserCreate, admin_id: str) -> User:
        existing = self.user_repo.get_user_by_email(email=data.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"error": "Email already registered"},
            )

        role = self.role_repo.get_role_by_name(name=data.role_name)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": f"Role '{data.role_name}' not found"},
            )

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
            action="CREATE_USER",
            entity="User",
            entity_id=str(user.id),
            details=f"Admin created user with role: {role.name}",
            timestamp=user.created_at,
        )

        with transaction(db=self.db):
            user = self.user_repo.create_user(user=user)
            self.audit_repo.create_audit_log(audit_log=audit_log)

        logger.info(f"Admin {admin_id} created user {user.email}")
        return user

    def list_all_users(self, limit: int, offset: int) -> UserListResponse:
        users =  self.user_repo.list_users(limit=limit, offset=offset)
        total =  self.user_repo.conut_users()
        return UserListResponse(
            total=total,
            limit=limit,
            offset=offset,
            items=[UserResponse.model_validate(u) for u in users],
        )

    def update_user(
        self, user_id: str, data: UserUpdate, admin_id: str
    ) -> User:
        user = self.user_repo.get_user_by_id(user_id=user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "User not found"},
            )

        # if data.name is not None:
        #     user.name = data.name
        # if data.email is not None:
        #     user.email = data.email.lower()
        # if data.is_active is not None:
        #     user.is_active = data.is_active
        # if data.role_name is not None:
        #     role =  self.role_repo.get_by_name(data.role_name)
        #     if not role:
        #         raise HTTPException(
        #             status_code=status.HTTP_400_BAD_REQUEST,
        #             detail={"error": f"Role '{data.role_name}' not found"},
        #         )
        #     user.role_id = role.id
        if data.role_name:
            role = self.role_repo.get_role_by_name(name=data.role_name)
            if not role:
                raise HTTPException(status_code=404, detail=f"Role {data.role_name} is not valid.")

        with transaction(db=self.db):
            user = self.user_repo.update_user(payload=data, user=user, role_id=role.id)

            audit_log = AuditLog(
                id=generate_id(),
                user_id=admin_id,
                action="UPDATE_USER",
                entity="User",
                entity_id=str(user_id),
                timestamp=utc_now(),        
            )

            self.audit_repo.create_audit_log(audit_log=audit_log)


        logger.info(f"Admin {admin_id} updated user {user_id}")
        return user

    def soft_delete_user(self, user_id: str, admin_id: str) -> dict:
        user =  self.user_repo.get_user_by_id(user_id=user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "User not found"},
            )
        
        data = UserUpdate(
            is_active=False,
        )

        with transaction(db=self.db):
            self.user_repo.update_user(user=user, payload=data)

            audit_log = AuditLog(
                id=generate_id(),
                user_id=admin_id,
                action="DEACTIVATE_USER",
                entity="User",
                entity_id=str(user_id),
                timestamp=utc_now(),
            )

            self.audit_repo.create_audit_log(audit_log=audit_log)
        
        logger.info(f"Admin {admin_id} deactivated user {user_id}")
        return {"message": "User deactivated successfully"}

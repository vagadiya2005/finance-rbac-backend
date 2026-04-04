from typing import Optional, List
from loguru import logger
from app.models.user import User
from app.repositories.audit_log_repo import AuditLogRepository
from app.schemas.audit_log import AuditLogListResponse, AuditLogResponse
from app.exceptions.exceptions import ForbiddenException
from app.values.constants import Role

class AuditLogService:

    def __init__(self, db):
        self.db = db
        self._repo: Optional[AuditLogRepository] = None

    @property
    def repo(self) -> AuditLogRepository:
        if self._repo is None:
            self._repo = AuditLogRepository(db=self.db)
        return self._repo

    @staticmethod
    def _role_name(current_user: User) -> str:
        return current_user.role.name if current_user.role else ""

    def list_logs(
        self,
        current_user: User,
        limit: int,
        offset: int,
        user_id: Optional[str] = None,
        entity: Optional[str] = None,
        action: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> AuditLogListResponse:

        role = self._role_name(current_user)

        if role == Role.Viewer:
            logger.warning(
                "Viewer %s attempted to access audit logs — blocked", current_user.id
            )
            raise ForbiddenException(permission="view_audit_logs")

        if role == Role.Analyst:
            if user_id and user_id != current_user.id:
                logger.warning(
                    "Analyst %s tried to view logs for user %s — forced to own logs",
                    current_user.id,
                    user_id,
                )
            user_id = current_user.id  

        logs = self.repo.list_logs(
            limit=limit,
            offset=offset,
            user_id=user_id,
            entity=entity,
            action=action,
            ip_address=ip_address,
        )
        total = self.repo.count_logs(
            user_id=user_id,
            entity=entity,
            action=action,
            ip_address=ip_address,
        )

        return AuditLogListResponse(
            total=total,
            limit=limit,
            offset=offset,
            items=[AuditLogResponse.model_validate(log) for log in logs],
        )

    def get_entities(self, current_user: User) -> List[str]:
        role = self._role_name(current_user)

        if role == Role.Viewer:
            raise ForbiddenException(permission="view_audit_logs")

        scope_user_id = current_user.id if role == Role.Analyst else None
        return self.repo.distinct_entities(user_id=scope_user_id)

    def get_actions(self, current_user: User) -> List[str]:
        role = self._role_name(current_user)

        if role == Role.Viewer:
            raise ForbiddenException(permission="view_audit_logs")

        scope_user_id = current_user.id if role == Role.Analyst else None
        return self.repo.distinct_actions(user_id=scope_user_id)

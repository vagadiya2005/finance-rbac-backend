from sqlalchemy.ext.asyncio import AsyncSession
from app.models.audit_log import AuditLog
from typing import Optional
import uuid
from app.repositories.base import BaseRepository

class AuditLogRepository(BaseRepository[AuditLog]):

    def __init__(self, db: AsyncSession):
        super().__init__(model=AuditLog, db=db)

    def create_audit_log(self, audit_log: AuditLog):
        self.db.add(audit_log)
        return audit_log
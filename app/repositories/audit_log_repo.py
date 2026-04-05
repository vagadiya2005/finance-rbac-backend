from typing import Optional, List
from sqlalchemy import func, distinct
from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog
from app.repositories.base import BaseRepository


class AuditLogRepository(BaseRepository[AuditLog]):
    def __init__(self, db: Session):
        super().__init__(model=AuditLog, db=db)

    def create_audit_log(self, audit_log: AuditLog) -> AuditLog:
        self.db.add(audit_log)
        return audit_log

    def _apply_filters(
        self,
        query,
        user_id: Optional[str],
        entity: Optional[str],
        action: Optional[str],
        ip_address: Optional[str],
    ):
        """Chain WHERE clauses onto any AuditLog query. Only active filters are applied."""
        if user_id:
            query = query.filter(AuditLog.user_id == user_id)
        if entity:
            query = query.filter(AuditLog.entity == entity)
        if action:
            query = query.filter(AuditLog.action == action)
        if ip_address:
            query = query.filter(AuditLog.ip_address.ilike(f"%{ip_address}%"))
        return query

    def list_logs(
        self,
        limit: int,
        offset: int,
        user_id: Optional[str] = None,
        entity: Optional[str] = None,
        action: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> List[AuditLog]:
        query = self.db.query(AuditLog)
        query = self._apply_filters(query, user_id, entity, action, ip_address)
        query = query.order_by(AuditLog.timestamp.desc())
        return query.offset(offset).limit(limit).all()

    def count_logs(
        self,
        user_id: Optional[str] = None,
        entity: Optional[str] = None,
        action: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> int:
        query = self.db.query(func.count(AuditLog.id))
        query = self._apply_filters(query, user_id, entity, action, ip_address)
        return query.scalar() or 0

    def distinct_entities(self, user_id: Optional[str] = None) -> List[str]:
        query = self.db.query(distinct(AuditLog.entity))
        if user_id:
            query = query.filter(AuditLog.user_id == user_id)
        return [row[0] for row in query.all()]

    def distinct_actions(self, user_id: Optional[str] = None) -> List[str]:
        query = self.db.query(distinct(AuditLog.action))
        if user_id:
            query = query.filter(AuditLog.user_id == user_id)
        return [row[0] for row in query.all()]

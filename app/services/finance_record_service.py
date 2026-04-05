from loguru import logger
from app.models.financial_record import FinancialRecord, RecordType
from app.models.user import User
from typing import Optional
from app.models.audit_log import AuditLog
from app.repositories.finance_record_repo import FinancialRecordRepository
from app.repositories.audit_log_repo import AuditLogRepository
from app.schemas.financial_record import (
    RecordCreate,
    RecordUpdate,
    RecordFilters,
    RecordListResponse,
    RecordResponse,
)
from app.core.transaction import transaction
from app.utils.id import generate_id
from app.utils.timezone import utc_now
from app.values.constants import AuditAction, AuditEntity
from app.exceptions.exceptions import NotFoundException


class FinancialRecordService:
    def __init__(self, db):
        self.db = db
        self.repo = FinancialRecordRepository(db)
        self._audit_repo = None

    @property
    def audit_repo(self):
        if self._audit_repo is None:
            self._audit_repo = AuditLogRepository(db=self.db)
        return self._audit_repo

    def create_record(
        self, data: RecordCreate, current_user: User, ip: Optional[str]
    ) -> FinancialRecord:

        record = FinancialRecord(
            id=generate_id(),
            user_id=current_user.id,
            amount=data.amount,
            type=RecordType(data.type.value),
            category=data.category,
            date=data.date,
            description=data.description,
            created_at=utc_now(),
            updated_at=utc_now(),
            deleted_at=None,
        )

        audit_log = AuditLog(
            id=generate_id(),
            user_id=current_user.id,
            action=AuditAction.Create.value,
            entity=AuditEntity.FinancialRecord.value,
            entity_id=str(record.id),
            details=f"type={record.type} amount={record.amount} category={record.category}",
            timestamp=record.created_at,
            ip_address=ip,
        )
        with transaction(db=self.db):
            record = self.repo.create_finance_record(record=record)
            self.audit_repo.create_audit_log(audit_log=audit_log)

        logger.info(f"Record created by user {current_user.id}: amount={record.amount}")
        return record

    def get_records(
        self, filters: RecordFilters, current_user: User, is_admin: bool = False
    ) -> RecordListResponse:
        user_id = None if is_admin else current_user.id
        record_type = RecordType(filters.type.value) if filters.type else None

        items, total = self.repo.get_filtered_finance_records(
            user_id=user_id,
            date_from=filters.date_from,
            date_to=filters.date_to,
            category=filters.category,
            record_type=record_type,
            limit=filters.limit,
            offset=filters.offset,
            is_admin=is_admin,
        )
        return RecordListResponse(
            total=total,
            limit=filters.limit,
            offset=filters.offset,
            items=[RecordResponse.model_validate(r) for r in items],
        )

    def get_record_by_id(
        self, record_id: str, current_user: User, is_admin: bool = False
    ) -> FinancialRecord:
        user_id = None if is_admin else current_user.id
        record = self.repo.get_finance_record_by_id(
            record_id=record_id, user_id=user_id
        )
        if not record:
            raise NotFoundException(resource="Record")
        return record

    def update_record(
        self,
        record_id: str,
        data: RecordUpdate,
        current_user: User,
        is_admin: bool = False,
        ip: str = None,
    ) -> FinancialRecord:
        record = self.get_record_by_id(
            record_id=record_id, current_user=current_user, is_admin=is_admin
        )

        with transaction(db=self.db):
            self.repo.update_finance_record(payload=data, record=record)

            audit_log = AuditLog(
                id=generate_id(),
                user_id=current_user.id,
                action=AuditAction.Update.value,
                entity=AuditEntity.FinancialRecord.value,
                entity_id=str(record_id),
                details=f"Record {record_id} updated by user {current_user.id}",
                timestamp=utc_now(),
                ip_address=ip,
            )

            self.audit_repo.create_audit_log(audit_log=audit_log)

        logger.info(f"Record {record_id} updated by user {current_user.id}")
        return record

    def delete_record(
        self,
        record_id: str,
        current_user: User,
        is_admin: bool = False,
        ip: str = None,
    ) -> dict:

        record = self.get_record_by_id(
            record_id=record_id, current_user=current_user, is_admin=is_admin
        )

        with transaction(db=self.db):
            self.repo.soft_delete_finance_record(record=record)

            audit_log = AuditLog(
                id=generate_id(),
                user_id=current_user.id,
                action=AuditAction.SoftDelete.value,
                entity=AuditEntity.FinancialRecord.value,
                entity_id=record_id,
                details=f"Record {record_id} soft-deleted by user {current_user.id}",
                timestamp=utc_now(),
                ip_address=ip,
            )
            self.audit_repo.create_audit_log(audit_log=audit_log)

        logger.info(f"Record {record_id} soft-deleted by user {current_user.id}")
        return {"message": "Record deleted successfully"}

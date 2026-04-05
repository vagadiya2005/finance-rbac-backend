from typing import Optional, List
from datetime import date
from decimal import Decimal
from sqlalchemy import func, extract, case
from app.models.financial_record import FinancialRecord, RecordType
from app.repositories.base import BaseRepository
from app.schemas.financial_record import RecordUpdate
from app.utils.timezone import utc_now


class FinancialRecordRepository(BaseRepository[FinancialRecord]):
    def __init__(self, db):
        super().__init__(model=FinancialRecord, db=db)

    def create_finance_record(self, record: FinancialRecord):
        self.db.add(record)
        return record

    def get_finance_record_by_id(self, record_id: str, user_id: Optional[str]):
        query = self.db.query(FinancialRecord).filter(
            FinancialRecord.id == record_id, FinancialRecord.deleted_at.is_(None)
        )

        if user_id:
            query = query.filter(FinancialRecord.user_id == user_id)

        return query.one_or_none()

    def update_finance_record(self, payload: RecordUpdate, record: FinancialRecord):
        if payload.amount:
            record.amount = payload.amount
        if payload.category:
            record.category = payload.category
        if payload.date:
            record.date = payload.date
        if payload.description:
            record.description = payload.description
        if payload.type:
            record.type = RecordType(payload.type.value)

        return record

    def get_filtered_finance_records(
        self,
        user_id: Optional[str],
        date_from: Optional[date],
        date_to: Optional[date],
        category: Optional[str],
        record_type: Optional[RecordType],
        limit: int,
        offset: int,
        is_admin: bool = False,
    ) -> tuple[List[FinancialRecord], int]:
        """Return paginated records with total count."""

        query = self.db.query(FinancialRecord).filter(
            FinancialRecord.deleted_at.is_(None)
        )

        if not is_admin:
            query = query.filter(FinancialRecord.user_id == user_id)
        if date_from:
            query = query.filter(FinancialRecord.date >= date_from)
        if date_to:
            query = query.filter(FinancialRecord.date <= date_to)
        if category:
            query = query.filter(FinancialRecord.category.ilike(f"%{category}%"))
        if record_type:
            query = query.filter(FinancialRecord.type == record_type)

        # Count
        total = query.count()

        # Data
        items = (
            query.order_by(FinancialRecord.date.desc())
            .limit(limit)
            .offset(offset)
            .all()
        )

        return items, total

    def soft_delete_finance_record(self, record: FinancialRecord) -> FinancialRecord:
        record.deleted_at = utc_now()
        return record

    def get_finance_record_summary(self, user_id: str, is_admin: bool = False):
        query = self.db.query(
            func.coalesce(
                func.sum(
                    case(
                        (
                            FinancialRecord.type == RecordType.income,
                            FinancialRecord.amount,
                        ),
                        else_=0,
                    )
                ),
                Decimal("0"),
            ).label("total_income"),
            func.coalesce(
                func.sum(
                    case(
                        (
                            FinancialRecord.type == RecordType.expense,
                            FinancialRecord.amount,
                        ),
                        else_=0,
                    )
                ),
                Decimal("0"),
            ).label("total_expense"),
            func.count(FinancialRecord.id).label("record_count"),
        ).filter(FinancialRecord.deleted_at.is_(None))

        if not is_admin:
            query = query.filter(FinancialRecord.user_id == user_id)

        return query.one()

    def get_category_wise_record(self, user_id: str, is_admin: bool = False):
        total_amount = func.sum(FinancialRecord.amount)

        query = self.db.query(
            FinancialRecord.category,
            FinancialRecord.type,
            total_amount.label("total"),
            func.count(FinancialRecord.id).label("count"),
        ).filter(FinancialRecord.deleted_at.is_(None))

        if not is_admin:
            query = query.filter(FinancialRecord.user_id == user_id)

        query = query.group_by(
            FinancialRecord.category,
            FinancialRecord.type,
        ).order_by(total_amount.desc())

        return query.all()

    def get_monthly_trends(self, user_id: str, is_admin: bool = False):
        """Monthly GROUP BY using SQL EXTRACT for year and month."""

        income_sum = func.coalesce(
            func.sum(
                case(
                    (FinancialRecord.type == RecordType.income, FinancialRecord.amount),
                    else_=0,
                )
            ),
            Decimal("0"),
        ).label("income")

        expense_sum = func.coalesce(
            func.sum(
                case(
                    (
                        FinancialRecord.type == RecordType.expense,
                        FinancialRecord.amount,
                    ),
                    else_=0,
                )
            ),
            Decimal("0"),
        ).label("expense")

        year = extract("year", FinancialRecord.date)
        month = extract("month", FinancialRecord.date)

        query = self.db.query(
            year.label("year"),
            month.label("month"),
            income_sum,
            expense_sum,
        ).filter(FinancialRecord.deleted_at.is_(None))

        if not is_admin:
            query = query.filter(FinancialRecord.user_id == user_id)

        query = query.group_by(year, month).order_by(year.asc(), month.asc())

        return query.all()

    def get_recent_financial_records(
        self, user_id: str, limit: int = 10, is_admin: bool = False
    ) -> List[FinancialRecord]:

        query = self.db.query(FinancialRecord).filter(
            FinancialRecord.deleted_at.is_(None)
        )

        if not is_admin:
            query = query.filter(FinancialRecord.user_id == user_id)

        query = query.order_by(FinancialRecord.created_at.desc()).limit(limit)

        return query.all()

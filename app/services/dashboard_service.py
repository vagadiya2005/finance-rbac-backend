from loguru import logger
from decimal import Decimal
from app.models.user import User
from app.repositories.finance_record_repo import FinancialRecordRepository
from app.repositories.audit_log_repo import AuditLogRepository
from decimal import Decimal
from app.models.user import User
from app.repositories.finance_record_repo import FinancialRecordRepository
from app.schemas.dashboard import (
    SummaryResponse,
    CategoryWiseResponse,
    CategoryBreakdown,
    TrendResponse,
    MonthlyTrend,
    RecentActivityResponse,
    RecentActivity,
)

class DashBoardService:
    def __init__(self, db):
        self.db = db
        self.repo = FinancialRecordRepository(db)
        self._audit_repo = None
    
    @property
    def audit_repo(self):
        if self._audit_repo is None:
            self._audit_repo = AuditLogRepository(db=self.db)


    def get_summary(self, user: User, is_admin: bool = False) -> SummaryResponse:
        row = self.repo.get_finance_record_summary(user_id=user.id, is_admin=is_admin)
        total_income = Decimal(str(row.total_income or 0))
        total_expense = Decimal(str(row.total_expense or 0))
        return SummaryResponse(
            total_income=total_income,
            total_expense=total_expense,
            net_balance=total_income - total_expense,
            record_count=row.record_count,
        )

    def get_category_wise(
        self, user: User, is_admin: bool = False
    ) -> CategoryWiseResponse:
        rows =  self.repo.get_category_wise_record(user_id=user.id, is_admin=is_admin)
        items = [
            CategoryBreakdown(
                category=row.category,
                type=row.type.value,
                total=Decimal(str(row.total)),
                count=row.count,
            )
            for row in rows
        ]
        return CategoryWiseResponse(items=items)

    def get_trends(self, user: User, is_admin: bool = False) -> TrendResponse:
        rows = self.repo.get_monthly_trends(user_id=user.id, is_admin=is_admin)
        items = [
            MonthlyTrend(
                year=int(row.year),
                month=int(row.month),
                income=Decimal(str(row.income)),
                expense=Decimal(str(row.expense)),
                net=Decimal(str(row.income)) - Decimal(str(row.expense)),
            )
            for row in rows
        ]
        return TrendResponse(items=items)

    def get_recent_activity(
        self, user: User, limit: int = 10, is_admin: bool = False
    ) -> RecentActivityResponse:
        records = self.repo.get_recent_financial_records(user_id=user.id, limit=limit, is_admin=is_admin)
        items = [
            RecentActivity(
                id=str(r.id),
                amount=r.amount,
                type=r.type.value,
                category=r.category,
                date=str(r.date),
                description=r.description,
                created_at=r.created_at,
            )
            for r in records
        ]
        return RecentActivityResponse(items=items)



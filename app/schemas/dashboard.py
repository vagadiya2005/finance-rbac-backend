from pydantic import BaseModel, Field
from typing import List, Optional
from decimal import Decimal
from datetime import datetime


class SummaryResponse(BaseModel):
    """Overall financial summary computed via SQL aggregation (not Python loops)."""
    total_income: Decimal
    total_expense: Decimal
    net_balance: Decimal
    record_count: int

    model_config = {
        "json_schema_extra": {
            "example": {
                "total_income": "50000.0000",
                "total_expense": "32000.0000",
                "net_balance": "18000.0000",
                "record_count": 47,
            }
        }
    }


class CategoryBreakdown(BaseModel):
    category: str
    type: str
    total: Decimal
    count: int


class CategoryWiseResponse(BaseModel):
    """Category-wise aggregation using SQL GROUP BY."""
    items: List[CategoryBreakdown]


class MonthlyTrend(BaseModel):
    year: int
    month: int
    income: Decimal
    expense: Decimal
    net: Decimal


class TrendResponse(BaseModel):
    """Monthly aggregation trends using SQL GROUP BY on date columns."""
    items: List[MonthlyTrend]


class RecentActivity(BaseModel):
    id: str
    amount: Decimal
    type: str
    category: str
    date: str
    description: Optional[str]
    created_at: datetime


class RecentActivityResponse(BaseModel):
    """The most recent N financial records for the authenticated user."""
    items: List[RecentActivity]

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
from datetime import date as dt_date
from decimal import Decimal
import enum


class RecordTypeEnum(str, enum.Enum):
    income = "income"
    expense = "expense"


class RecordCreate(BaseModel):
    amount: Decimal = Field(..., gt=0, max_digits=19, decimal_places=4)
    type: RecordTypeEnum
    category: str = Field(..., min_length=1, max_length=100)
    date: dt_date
    description: Optional[str] = Field(None, max_length=1000)

    @field_validator("amount")
    def validate_amount_positive(cls, v):
        if v <= 0:
            raise ValueError("amount must be greater than 0")
        return v

    @field_validator("category")
    def clean_category(cls, v):
        return v.strip()

    model_config = {
        "json_schema_extra": {
            "example": {
                "amount": "1500.00",
                "type": "income",
                "category": "Salary",
                "date": "2024-01-15",
                "description": "Monthly salary deposit",
            }
        }
    }


class RecordUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0, max_digits=19, decimal_places=4)
    type: Optional[RecordTypeEnum] = None
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    date: Optional[dt_date] = None
    description: Optional[str] = Field(None, max_length=1000)

    @field_validator("category")
    def clean_category(cls, v):
        return v.strip()

    model_config = {
        "json_schema_extra": {
            "example": {
                "amount": "2000.00",
                "category": "Freelance",
                "description": "Updated description",
            }
        }
    }


class RecordResponse(BaseModel):
    id: str
    user_id: str
    amount: Decimal
    type: RecordTypeEnum
    category: str
    date: dt_date
    description: Optional[str]
    deleted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "id": "rec_001",
                "user_id": "usr_001",
                "amount": "1500.0000",
                "type": "income",
                "category": "Salary",
                "date": "2024-01-15",
                "description": "Monthly salary deposit",
                "deleted_at": None,
                "created_at": "2024-01-15T09:00:00Z",
                "updated_at": "2024-01-15T09:00:00Z",
            }
        },
    }


class RecordListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: List[RecordResponse]


class RecordFilters(BaseModel):
    date_from: Optional[dt_date] = Field(None, example="2024-01-01")
    date_to: Optional[dt_date] = Field(None, example="2024-01-31")
    category: Optional[str] = None
    type: Optional[RecordTypeEnum] = None
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

    @field_validator("date_to")
    def validate_date_range(cls, v, info):
        date_from = info.data.get("date_from")
        if v and date_from and v < date_from:
            raise ValueError("date_to must be greater than or equal to date_from")
        return v

    @field_validator("category")
    def clean_category(cls, v):
        return v.strip() if v else v

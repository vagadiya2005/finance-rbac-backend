import enum
from sqlalchemy import (
    Column,
    String,
    ForeignKey,
    DateTime,
    Date,
    Enum,
    Text,
    DECIMAL,
)
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.utils.timezone import utc_now
from app.utils.id import generate_id


class RecordType(str, enum.Enum):
    income = "income"
    expense = "expense"


class FinancialRecord(Base):

    __tablename__ = "financial_records"

    id = Column(Text, primary_key=True, default=generate_id(), index=True)
    user_id = Column(
        Text,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    # Supports values up to 999,999,999,999,999.9999 — more than enough for fintech
    amount = Column(DECIMAL(precision=19, scale=4), nullable=False)

    type = Column(Enum(RecordType, name="record_type_enum"), nullable=False)
    category = Column(String(100), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    description = Column(Text, nullable=True)
    deleted_at = Column(DateTime(timezone=True), nullable=True, index=True)

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now(),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=utc_now(),
        onupdate=utc_now(),
        nullable=False,
    )

    user = relationship("User", back_populates="financial_records")

    def __repr__(self) -> str:
        return f"<FinancialRecord id={self.id} type={self.type} amount={self.amount}>"

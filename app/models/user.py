from sqlalchemy import Column, String, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.utils.timezone import utc_now
from app.utils.id import generate_id


class User(Base):
    __tablename__ = "users"

    id = Column(
        Text,
        primary_key=True,
        default=generate_id(),
        index=True,
    )
    name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)

    # FK to roles table — role is fetched fresh on every request (no JWT caching)
    role_id = Column(
        Text,
        ForeignKey("roles.id", ondelete="RESTRICT"),
        nullable=False,
    )
    deleted_at = Column(DateTime, default=None, nullable=True)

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

    # ORM relationships
    role = relationship("Role", back_populates="users", lazy="selectin")
    financial_records = relationship("FinancialRecord", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email} role={self.role_id}>"

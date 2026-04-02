from sqlalchemy import Column, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.utils.timezone import utc_now  
from app.utils.id import generate_id


class AuditLog(Base):

    __tablename__ = "audit_logs"

    id = Column(Text, primary_key=True, default=generate_id())
    user_id = Column(
        Text,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    action = Column(String(100), nullable=False)     # e.g., "CREATE", "UPDATE", "DELETE"
    entity = Column(String(100), nullable=False)     # e.g., "FinancialRecord", "User"
    entity_id = Column(String(255), nullable=True)   # UUID of affected entity
    details = Column(Text, nullable=True)            # JSON or human-readable context
    ip_address = Column(String(45), nullable=True)   # IPv4 or IPv6

    timestamp = Column(
        DateTime(timezone=True),
        default=utc_now(),
        nullable=False,
        index=True,
    )
    user = relationship("User", back_populates="audit_logs")

    def __repr__(self) -> str:
        return f"<AuditLog action={self.action} entity={self.entity} user={self.user_id}>"

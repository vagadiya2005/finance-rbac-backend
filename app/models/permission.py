import uuid
from sqlalchemy import Column, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.utils.id import generate_id


class Permission(Base):

    __tablename__ = "permissions"

    id = Column(Text, primary_key=True, default=generate_id())
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(String(255), nullable=True)

    role_permissions = relationship("RolePermission", back_populates="permission")

    def __repr__(self) -> str:
        return f"<Permission id={self.id} name={self.name}>"

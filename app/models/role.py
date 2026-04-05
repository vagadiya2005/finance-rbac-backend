from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.utils.id import generate_id


class Role(Base):
    __tablename__ = "roles"

    id = Column(Text, primary_key=True, default=generate_id())
    name = Column(String(100), unique=True, nullable=False, index=True)

    # Relationships
    users = relationship("User", back_populates="role")
    role_permissions = relationship("RolePermission", back_populates="role")

    def __repr__(self) -> str:
        return f"<Role id={self.id} name={self.name}>"

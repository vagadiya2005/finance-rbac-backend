from typing import Optional
from app.models.role import Role
from app.repositories.base import BaseRepository


class RoleRepository(BaseRepository[Role]):
    """Handles role lookups."""

    def __init__(self, db):
        super().__init__(model=Role, db=db)

    def get_role_by_name(self, name: str) -> Optional[Role]:
        role = self.db.query(Role).filter(Role.name == name).first()
        return role

    def get_role_by_id(self, role_id: str) -> Optional[Role]:
        role = self.db.query(Role).filter(Role.id == role_id).first()
        return role

    def list_roles(self):
        roles = self.db.query(Role).all()
        return roles

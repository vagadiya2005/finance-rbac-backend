from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.orm import Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.models.role import Role
from app.models.permission import Permission
from app.models.role_permission import RolePermission
from app.repositories.base import BaseRepository
from app.schemas.user import UserUpdate
from app.repositories.role_repo import RoleRepository
from fastapi import HTTPException



class UserRepository(BaseRepository[User]):
    def __init__(self, db):
        super().__init__(model=User, db=db)

    def _apply_filters(self, query: Query, email: Optional[str], role: Optional[str]) -> Query:
        """Apply optional filters to a User query. Role join is skipped when not needed."""
        if email:
            query = query.filter(User.email.ilike(f"%{email}%"))
        if role:
            query = query.join(Role, User.role_id == Role.id).filter(Role.name == role)
        return query


    def get_user_by_id(self, user_id: str) -> User | None:
        user = self.db.query(User).filter(User.id == user_id, User.is_active == True).first()
        return user

    def get_user_by_email(self, email: str) -> User | None:
        user = self.db.query(User).filter(User.email == email, User.is_active == True).first()
        return user


    def list_users(
        self,
        limit: int,
        offset: int,
        email: Optional[str] = None,
        role: Optional[str] = None,
    ) -> list[User]:
        query = self.db.query(User)
        query = self._apply_filters(query, email=email, role=role)
        return query.offset(offset).limit(limit).all()

    def conut_users(
        self,
        email: Optional[str] = None,
        role: Optional[str] = None,
    ) -> int:
        query = self.db.query(func.count(User.id))
        query = self._apply_filters(query, email=email, role=role)
        return query.scalar() or 0
    
    def create_user(self, user: User) -> User | None:
        self.db.add(user)
        return user
    
    def update_user(self, user: User, payload: UserUpdate, role_id: Optional[str]) -> User | None:
        if payload.email:
            user.email = payload.email

        if payload.is_active:
            user.is_active = payload.is_active

        if payload.role_name:
            user.name = payload.role_name

        if payload.role_name:
                user.role_id = role_id
        
        return user

    def get_user_permission(self, role_id: str) -> list[str] | None:

        result =  self.db.execute(
            select(Permission.name)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .where(RolePermission.role_id == role_id)
        )
        return list(result.scalars().all())
    



    

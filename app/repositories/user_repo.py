from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.models.role import Role
from app.models.permission import Permission
from app.models.role_permission import RolePermission
import uuid
from app.repositories.base import BaseRepository
from app.schemas.user import UserUpdate
from app.repositories.role_repo import RoleRepository



class UserRepository(BaseRepository[User]):
    def __init__(self, db):
        super().__init__(model=User, db=db)

    def get_user_by_id(self, user_id: str) -> User | None:
        user = self.db.query(User).filter(User.id == user_id, User.is_active == True).first()
        return user

    def get_user_by_email(self, email: str) -> User | None:
        user = self.db.query(User).filter(User.email == email, User.is_active == True).first()
        print(user)
        return user

    def list_users(self,limit: int, offset: int):
        users = self.db.query(User).limit(limit).offset(offset).all()
        return users
    
    def conut_users(self) -> int | None:
        number_of_users = self.db.execute(select(func.count(User.id)))
        return number_of_users.scalar_one()
    
    def create_user(self, user: User) -> User | None:
        self.db.add(user)
        return user
    
    def update_user(self, user: User, payload: UserUpdate) -> User | None:
        if payload.email:
            user.email = payload.email

        if payload.is_active:
            user.is_active = payload.is_active

        if payload.name:
            user.name = payload.name

        if payload.role_name:
            role = RoleRepository(db=self.db).get_role_by_name(name=payload.name)
            user.role_id = role.id
        
        return user

    def get_user_permission(self, role_id: str) -> list[str] | None:

        result =  self.db.execute(
            select(Permission.name)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .where(RolePermission.role_id == role_id)
        )
        return list(result.scalars().all())
    



    

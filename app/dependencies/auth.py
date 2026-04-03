from typing import Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from loguru import logger
from sqlalchemy.orm import Session
from app.core.security import decode_access_token
from app.core.database import get_db
from app.models.user import User
from app.repositories.user_repo import UserRepository

# HTTP Bearer token extractor
bearer_scheme = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={"error": "Could not validate credentials"},
        headers={"WWW-Authenticate": "Bearer"},
    )

    token = credentials.credentials
    user_id = decode_access_token(token)

    if not user_id:
        logger.warning("Invalid or expired JWT token presented")
        raise credentials_exception

    user = UserRepository(db).get_user_by_id(user_id=user_id)

    if not user:
        logger.warning(f"JWT token for unknown/inactive user: {user_id}")
        raise credentials_exception
    
    print("🔥 get_current_user called")

    return user

def require_permission(permission_name: str) -> Callable:

    def permission_checker(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> User:
        repo = UserRepository(db)
        print("----repo init in permission checker------")
        permissions = repo.get_user_permission(role_id=current_user.role_id)
        print("------permission gotten.-----------")

        if permission_name not in permissions:
            logger.warning(
                "Permission denied: user=%s role=%s required=%s has=%s",
                current_user.id,
                current_user.role_id,
                permission_name,
                permissions,
            )


            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "error": "Permission denied",
                    "required_permission": permission_name,
                },
            )
        
        print("---condition check pass-------")
        print("----current user : ", current_user)

        return current_user
    
    print("---current user returned---------")

    return permission_checker


def require_admin() -> Callable:
    return require_permission("manage_users")

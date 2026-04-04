from enum import Enum
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import datetime
from app.values.default_values import DEFAULT_USER_ROLE


class UserRole(str, Enum):
    """Valid role names — drives the dropdown in Swagger UI."""
    Viewer  = "Viewer"
    Analyst = "Analyst"
    Admin   = "Admin"


class RoleResponse(BaseModel):
    id: str
    name: str

    model_config = {"from_attributes": True}


class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    role_name: str = Field(default=DEFAULT_USER_ROLE)

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Bob Smith",
                "email": "bob@example.com",
                "password": "SecurePass1",
                "role_name": "Analyst",
            }
        }
    }


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=150)
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None
    role_name: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Bob Updated",
                "is_active": False,
                "role_name": "Viewer",
            }
        }
    }


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    is_active: bool
    role: RoleResponse
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "name": "Bob Smith",
                "email": "bob@example.com",
                "is_active": True,
                "role": {"id": "550e8400-e29b-41d4-a716-446655440001", "name": "Analyst"},
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z",
            }
        },
    }


class UserListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: List[UserResponse]

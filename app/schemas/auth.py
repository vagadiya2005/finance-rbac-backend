from pydantic import BaseModel, EmailStr, Field
import re
from pydantic import field_validator
from app.values.default_values import DEFAULT_USER_ROLE


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=150, description="Full name")
    email: EmailStr = Field(..., description="Unique email address")
    password: str = Field(..., description="Account password")
    role_name: str = Field(
        default=DEFAULT_USER_ROLE,
        description="Role to assign: Viewer, Analyst, or Admin",
    )

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[0-9]", v):
            raise ValueError("Password must contain at least one digit")
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Admin User",
                "email": "admin@fintech.com",
                "password": "AdminPass1",
                "role_name": "Admin",
            }
        }
    }


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., description="Registered email address")
    password: str = Field(..., description="Account password")

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "admin@fintech.com",
                "password": "AdminPass1",
            }
        }
    }


class LoginResponse(BaseModel):
    access_token: str = Field(
        ...,
        description="JWT token — include as `Bearer <token>` on all protected requests",
    )
    token_type: str = Field(default="bearer")
    expires_in: int = Field(..., description="Token lifetime in seconds")

    model_config = {
        "json_schema_extra": {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 1800,
            }
        }
    }

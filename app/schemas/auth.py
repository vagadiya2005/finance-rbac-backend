from pydantic import BaseModel, EmailStr, Field, field_validator
import re
from app.values.default_values import DEFAULT_USER_ROLE


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=150, description="Full name")
    email: EmailStr = Field(..., description="Unique email address")
    # password: str = Field(..., min_length=8, max_length=128, description="Password")
    password: str = Field(..., description="Password")

    role_name: str = Field(
        default=DEFAULT_USER_ROLE,
        description="Role to assign: Viewer, Analyst, Admin",
    )

    # @field_validator("password")
    # @classmethod
    # def password_strength(cls, v: str) -> str:
    #     if not re.search(r"[A-Z]", v):
    #         raise ValueError("Password must contain at least one uppercase letter")
    #     if not re.search(r"[0-9]", v):
    #         raise ValueError("Password must contain at least one digit")
    #     return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Alice Johnson",
                "email": "alice@example.com",
                "password": "SecurePass1",
                "role_name": "Analyst",
            }
        }
    }


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., description="Registered email address")
    password: str = Field(..., description="Account password")

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "alice@example.com",
                "password": "SecurePass1",
            }
        }
    }


class LoginResponse(BaseModel):
    access_token: str = Field(..., description="JWT access token")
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

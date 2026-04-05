from pydantic import BaseModel, Field
from typing import Optional


class ErrorResponse(BaseModel):
    """Standard error shape for all API error responses."""

    error: str = Field(..., description="Short error message")
    details: Optional[str] = Field(None, description="Optional extended explanation")

    model_config = {
        "json_schema_extra": {
            "example": {
                "error": "Permission denied",
                "details": "You do not have the required permission: create_record",
            }
        }
    }


class PaginationParams(BaseModel):
    """Reusable pagination query parameters."""

    limit: int = Field(default=20, ge=1, le=100, description="Number of items per page")
    offset: int = Field(default=0, ge=0, description="Number of items to skip")

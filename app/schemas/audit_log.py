from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# Enums come from the centralized constants — never redefined here
from app.values.constants import AuditAction, AuditEntity


# ── Write-side schema (used internally when creating a log entry) ──────────
class AuditLogCreate(BaseModel):
    user_id: Optional[str]
    action: str
    entity: str
    entity_id: Optional[str]
    details: Optional[str]
    ip_address: Optional[str]


# ── Read-side schemas (used by GET /audit-logs) ───────────────────────────
class AuditLogResponse(BaseModel):
    id: str
    user_id: Optional[str]
    action: str
    entity: str
    entity_id: Optional[str]
    details: Optional[str]
    ip_address: Optional[str]
    timestamp: datetime

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "id": "abc123",
                "user_id": "usr_001",
                "action": AuditAction.CreateUser.value,
                "entity": AuditEntity.User.value,
                "entity_id": "usr_002",
                "details": "Admin created user with role: Analyst",
                "ip_address": "192.168.1.10",
                "timestamp": "2024-01-01T10:00:00Z",
            }
        },
    }


class AuditLogListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: List[AuditLogResponse]
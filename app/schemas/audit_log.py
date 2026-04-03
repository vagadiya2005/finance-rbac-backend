from pydantic import BaseModel, Field
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

class AuditLogCreate(BaseModel):
    user_id: Optional[str]
    action: str
    entity: str
    entity_id: Optional[str]
    details: Optional[str]
    ip_address: Optional[str]
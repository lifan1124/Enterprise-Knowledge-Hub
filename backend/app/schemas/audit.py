from datetime import datetime

from pydantic import BaseModel


class AuditLogPublic(BaseModel):
    id: int
    actor_id: str | None
    action: str
    entity_type: str
    entity_id: str | None
    detail: str | None
    created_at: datetime
    actor_name: str | None
    actor_email: str | None
    entity_name: str | None

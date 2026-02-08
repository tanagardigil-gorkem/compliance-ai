from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any


class IntegrationBase(BaseModel):
    name: str
    display_name: str
    is_active: bool = True


class IntegrationCreate(IntegrationBase):
    organization_id: int
    configuration: Optional[Dict[str, Any]] = None


class IntegrationResponse(IntegrationBase):
    id: int
    organization_id: int
    is_configured: bool
    configuration: Optional[Dict[str, Any]] = None
    last_sync_at: Optional[datetime] = None
    sync_status: str
    sync_error: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

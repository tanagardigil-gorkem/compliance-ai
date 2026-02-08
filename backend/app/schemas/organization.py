from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class OrganizationBase(BaseModel):
    name: str
    domain: str
    plan: str = "free"
    is_active: bool = True


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationResponse(OrganizationBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

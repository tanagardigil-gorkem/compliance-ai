from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.control import ControlCategory, ControlStatus


class ControlBase(BaseModel):
    name: str
    description: Optional[str] = None
    category: ControlCategory
    framework: str = "soc2"
    control_id: str
    assessment_frequency: str = "weekly"


class ControlCreate(ControlBase):
    organization_id: int


class ControlUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[ControlStatus] = None
    assessment_frequency: Optional[str] = None
    is_active: Optional[bool] = None


class ControlResponse(ControlBase):
    id: int
    organization_id: int
    status: ControlStatus
    last_assessed_at: Optional[datetime] = None
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

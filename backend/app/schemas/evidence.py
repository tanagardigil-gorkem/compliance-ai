from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any


class EvidenceBase(BaseModel):
    title: str
    description: Optional[str] = None
    evidence_type: str
    is_compliant: Optional[bool] = None
    compliance_score: Optional[int] = None


class EvidenceCreate(EvidenceBase):
    control_id: int
    organization_id: int
    integration_id: Optional[int] = None
    raw_data: Optional[Dict[str, Any]] = None
    processed_data: Optional[Dict[str, Any]] = None
    file_path: Optional[str] = None


class EvidenceResponse(EvidenceBase):
    id: int
    control_id: int
    organization_id: int
    integration_id: Optional[int] = None
    raw_data: Optional[Dict[str, Any]] = None
    processed_data: Optional[Dict[str, Any]] = None
    file_path: Optional[str] = None
    collected_at: datetime
    expires_at: Optional[datetime] = None
    is_archived: bool

    class Config:
        from_attributes = True

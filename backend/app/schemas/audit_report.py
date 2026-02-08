from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any


class AuditReportBase(BaseModel):
    title: str
    description: Optional[str] = None
    framework: str
    report_type: str = "comprehensive"


class AuditReportCreate(AuditReportBase):
    organization_id: int


class AuditReportResponse(AuditReportBase):
    id: int
    organization_id: int
    status: str
    file_path: Optional[str] = None
    json_data: Optional[Dict[str, Any]] = None
    compliance_score: Optional[int] = None
    control_count: Optional[int] = None
    passed_controls: Optional[int] = None
    failed_controls: Optional[int] = None
    generated_at: datetime
    expires_at: Optional[datetime] = None

    class Config:
        from_attributes = True

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.audit_report import AuditReport
from app.schemas.audit_report import AuditReportCreate, AuditReportResponse

router = APIRouter()


@router.get("/", response_model=List[AuditReportResponse])
async def get_reports(
    organization_id: Optional[int] = None,
    framework: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(AuditReport)
    
    if organization_id:
        query = query.filter(AuditReport.organization_id == organization_id)
    if framework:
        query = query.filter(AuditReport.framework == framework)
    
    return query.offset(skip).limit(limit).all()


@router.post("/", response_model=AuditReportResponse)
async def create_report(report: AuditReportCreate, db: Session = Depends(get_db)):
    db_report = AuditReport(**report.dict())
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    return db_report


@router.get("/{report_id}", response_model=AuditReportResponse)
async def get_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(AuditReport).filter(AuditReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.post("/{report_id}/generate")
async def generate_report_pdf(report_id: int, db: Session = Depends(get_db)):
    report = db.query(AuditReport).filter(AuditReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # TODO: Implement PDF generation logic
    report.status = "generating"
    db.commit()
    
    return {"message": "Report generation started", "report_id": report_id}

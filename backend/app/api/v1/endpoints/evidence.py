from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.evidence import Evidence
from app.schemas.evidence import EvidenceCreate, EvidenceResponse

router = APIRouter()


@router.get("/", response_model=List[EvidenceResponse])
async def get_evidence(
    control_id: Optional[int] = None,
    organization_id: Optional[int] = None,
    integration_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(Evidence)
    
    if control_id:
        query = query.filter(Evidence.control_id == control_id)
    if organization_id:
        query = query.filter(Evidence.organization_id == organization_id)
    if integration_id:
        query = query.filter(Evidence.integration_id == integration_id)
    
    return query.offset(skip).limit(limit).all()


@router.post("/", response_model=EvidenceResponse)
async def create_evidence(evidence: EvidenceCreate, db: Session = Depends(get_db)):
    db_evidence = Evidence(**evidence.dict())
    db.add(db_evidence)
    db.commit()
    db.refresh(db_evidence)
    return db_evidence


@router.get("/{evidence_id}", response_model=EvidenceResponse)
async def get_evidence_detail(evidence_id: int, db: Session = Depends(get_db)):
    evidence = db.query(Evidence).filter(Evidence.id == evidence_id).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    return evidence
